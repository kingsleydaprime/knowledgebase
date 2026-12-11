---
id: 27613192-f70c-4a8c-816c-fab70639aecd
---

# Background Jobs and Queues 2: Using Jobs Safely

The queue and the worker exist, but nothing uses them yet: receipts, webhooks and photos still happen in the request. What changes when they move to jobs — and what can go wrong in the move?

## Before you start
<!-- bite: 4b1b97b7-fa15-491f-b345-0a9cc29b32b7 -->

You should have:

1. Finished [[backend/frameworks/net-http/05-what-real-products-need/039-background-jobs-1|Background Jobs and Queues 1]], with the queue, the worker program and the one door into asynq.
2. [[backend/frameworks/net-http/05-what-real-products-need/036-payments-and-webhooks-1|Payments and Webhooks 1]]' `Settle` and [[backend/frameworks/net-http/05-what-real-products-need/038-payments-and-webhooks-3|Payments and Webhooks 3]]' sender loop, both about to change.
3. The upload handler and its photos from [[backend/frameworks/net-http/04-who-can-do-what/031-security-2|Security 2]].

After this lesson you will be able to:

1. Move receipts, webhooks and photo processing onto jobs, and delete the hand-made sender loop.
2. Log a failure to queue instead of returning it, where the work itself already succeeded — and know which sweeper catches it.
3. Process a photo late-finish safely: re-encode it, strip its metadata, and never overwrite a newer upload.

## What using a job safely is
<!-- bite: e9ba6b57-f498-4f59-b0d5-88720e1224b4 -->

**Using a job safely means the work can be queued twice, run twice, and run late — and none of those hurt.** At-least-once delivery guarantees the repeats; chosen `TaskID`s stop most duplicates; the work itself (a guarded update, a sent-marker check) absorbs the rest. And where the queueing itself can fail — Redis down at the wrong second — the truth stays in Postgres, so a sweeper can find the gap and queue the job again.

This is part 2 of 3 on background jobs. Part 1 built the queue and the worker; here the real work moves onto it. Part 3 puts jobs on a timetable and closes the Postgres–Redis gap for good.

## Where we stopped
<!-- bite: 548bbb87-bd70-4a50-9c0d-bffaa431abb9 -->

Background Jobs and Queues 1 ended with a worker that could send receipts, deliver webhooks and process photos — wired to nothing. `Settle` still sends nothing, the webhook sender loop still ticks every 5 seconds, and a photo is processed (or not) inside the upload request. The jobs exist. Now we use them.

## Step 4: using the jobs
<!-- bite: c7545ad4-de9e-4ddc-9bc0-5aaa3b83b11e -->

**Receipts.** In the payments service's `Settle`, from [[backend/frameworks/net-http/05-what-real-products-need/036-payments-and-webhooks-1|Payments and Webhooks 1]]:

```go
outcome, err := s.store.MarkSucceeded(ctx, reference)
if err != nil {
	return "", err
}
if outcome == Paid {
	if err := s.receipts.SendReceipt(ctx, p.ID); err != nil {
		s.log.Error("could not queue receipt", "payment", p.ID, "error", err) // the sweeper will catch it
	}
}
```

(`Service` gains a `receipts Receipts` field, passed in to `NewService`.) Only on `Paid`: the one call that actually changed the payment. Repeats of the webhook get `AlreadySettled` and queue nothing.

Notice a failure to queue is **logged, not returned**. The payment *is* settled; that's what the webhook was about. If we returned an error, Paystack would retry, `Settle` would find it already settled, and we still wouldn't queue the receipt. Step 7's sweeper is what catches it.

**Webhooks.** `Deliveries.Enqueue` now returns the new row's ID, and the orders adapter from [[backend/frameworks/net-http/05-what-real-products-need/038-payments-and-webhooks-3|Payments and Webhooks 3]] queues the job right after writing the row:

```go
id, err := deliveries.Enqueue(ctx, okadaURL, "order.ready", payload)
if err != nil {
	return err
}
return jobClient.DeliverWebhook(ctx, id)
```

Delete [[backend/frameworks/net-http/05-what-real-products-need/038-payments-and-webhooks-3|Payments and Webhooks 3]]' `Sender.Run`, `RunOnce`, `ClaimDue` and the `go sender.Run(...)` line in `run`. asynq now does the timing and the retries, and makes sure two workers never take the same job. `webhook_deliveries` stays as our **record** of every webhook: what was sent, when it was delivered, the last error. An admin's "retry" button just calls `DeliverWebhook(ctx, id)` again.

When a webhook fails for good, `Deliver` can't know it was the last try, but the error handler can. In the worker's `ErrorHandler`, for a `webhook:deliver` that failed for good, set `gave_up_at` on the row, so the sweeper in step 7 leaves it alone.

**Photos.** In [[backend/frameworks/net-http/04-who-can-do-what/031-security-2|Security 2]]' upload handler, after `SetPhoto`:

```go
if err := h.jobs.ProcessPhoto(r.Context(), id, name); err != nil {
	httpx.LoggerFrom(r.Context()).Error("could not queue photo", "error", err) // the original still shows
}
```

and the work, in `internal/menu/process.go`:

```go
// ProcessPhoto writes a large and a thumbnail JPEG for one uploaded photo.
func ProcessPhoto(ctx context.Context, store Store, photos *Photos, dishID int64, fileName string) error {
	f, err := photos.root.Open(fileName)
	if errors.Is(err, fs.ErrNotExist) {
		return fmt.Errorf("photo %s is gone: %w", fileName, asynq.SkipRetry)
	}
	if err != nil {
		return err
	}
	img, _, err := image.Decode(f)
	f.Close()
	if err != nil {
		return fmt.Errorf("can't decode %s: %v: %w", fileName, err, asynq.SkipRetry)
	}

	base := strings.TrimSuffix(fileName, path.Ext(fileName))
	large, thumb := base+"-large.jpg", base+"-thumb.jpg"
	if err := photos.writeJPEG(large, fit(img, 1200), 82); err != nil {
		return err
	}
	if err := photos.writeJPEG(thumb, square(img, 400), 75); err != nil {
		return err
	}
	return store.SetProcessedPhoto(ctx, dishID, fileName, large, thumb)
}
```

`fit` scales an image down so its longest side is at most `n` pixels, and `square` crops the middle and scales it to `n` by `n`. Both use `golang.org/x/image/draw`:

```go
func fit(src image.Image, n int) image.Image {
	b := src.Bounds()
	w, h := b.Dx(), b.Dy()
	if w <= n && h <= n {
		return src
	}
	if w >= h {
		w, h = n, h*n/w
	} else {
		w, h = w*n/h, n
	}
	dst := image.NewRGBA(image.Rect(0, 0, w, h))
	draw.CatmullRom.Scale(dst, dst.Bounds(), src, b, draw.Over, nil)
	return dst
}
```

(`square` is the same with a crop first; write it in the practice. `writeJPEG` creates the file through the `os.Root` from [[backend/frameworks/net-http/04-who-can-do-what/031-security-2|Security 2]] and calls `jpeg.Encode` with the quality given.)

Three things are going on:

1. **Re-encoding.** `image.Decode` turns the file into plain pixels, and `jpeg.Encode` writes a brand-new file from them. Anything hidden in the original ([[backend/frameworks/net-http/04-who-can-do-what/031-security-2|Security 2]]' worry) doesn't survive that, and neither does the metadata, including the GPS location phones put in photos: Go's encoder writes none. (Go's decoder also ignores the phone's "this photo is sideways" note, so some phone photos come out on their side. Reading that note needs a small EXIF library; it's a practice item.)
2. **`asynq.SkipRetry` for hopeless failures.** A file that won't decode will never decode, and a file that's gone won't come back. Fail now, no retries.
3. **`SetProcessedPhoto(ctx, dishID, fileName, large, thumb)` checks the file name.** Its SQL is `UPDATE dishes SET photo_large = $3, photo_thumb = $4 WHERE id = $1 AND photo = $2`. If the cook uploaded a *newer* photo while this job was running, the old job's result doesn't overwrite it. Jobs run late, and late work must not undo newer work.

Until the job finishes, the menu shows the original photo; after, v2's presenter adds `photoLargeUrl` and `thumbnailUrl`. Ada never waits for any of it.

## Seeing which way to be wrong
<!-- bite: 25f7aeeb-7ec5-41c7-8296-9b6e83c3455b -->

Every job in this lesson picks its failure direction on purpose.

![Choosing which way a job can be wrong: a receipt is sent first and marked after, so a crash in between means a second receipt — two is better than none. A refund (Payments and Webhooks 4) will choose the opposite: mark sending first, because money sent twice may never come back. A photo job that finishes late writes only if the file name still matches, so it never overwrites a newer upload](../../../images/nh-job-twice.svg)

## The Go in this lesson
<!-- bite: 5bcebc1a-95ea-41e6-9140-08228a4a9432 -->

1. **`errors.Is(err, fs.ErrNotExist)`** wrapped with `%w`: Recognise the one expected error, and hand the handler's own verdict to asynq by wrapping `asynq.SkipRetry` — "gone", and "can't decode", will never fix themselves.
2. **`image.Decode`** and **`jpeg.Encode`**: Decode turns the uploaded file into plain pixels; the encoder writes a brand-new JPEG from those pixels — and no metadata, including phone GPS. Quality is a number, 75–82 here.
3. **`golang.org/x/image/draw`**, `draw.CatmullRom.Scale(dst, dst.Bounds(), src, src.Bounds(), draw.Over, nil)`: Scale an image to a new one. `CatmullRom` is the slowest and best scaler in the package; `ApproxBiLinear` is faster.
4. **An update guarded by the old value**: `SetProcessedPhoto`'s `WHERE id = $1 AND photo = $2`. Late work must not undo newer work — the same guarded-update idea as the last plate, pointed at time instead of races.
5. **Log, don't return, a queueing failure**: `Settle` logs "could not queue receipt" and still settles. Returning the error would make Paystack retry a payment that already succeeded — and the retry would settle nothing and queue nothing either.

## Check your understanding
<!-- bite: 97986284-c24f-4799-bf75-7e123daa4135 -->

Try each one before you open the answer.

1. <!-- q: open id="288d05a3-2f86-419b-aa0b-3dc889fee97a" -->
   Redis is down for ten seconds just as Ada's payment settles. Follow her receipt: what happens, and how does it still get sent?

   <details><summary>Answer</summary>

   `MarkSucceeded` works (Postgres is fine) and `SendReceipt` fails to queue. The failure is logged, not returned, so the webhook still gets its 200 — the payment *is* settled, and returning an error would only make Paystack retry into `AlreadySettled`, queueing nothing. Within 10 minutes [[backend/frameworks/net-http/05-what-real-products-need/041-background-jobs-3|Background Jobs and Queues 3]]' sweeper finds a paid payment with no `receipt_sent_at` and queues the receipt, `TaskID` intact. Redis is back by then, and the worker sends it.

   </details>

2. <!-- q: open id="53609cb0-29ad-4698-8e85-324f76c19038" -->
   Why does `Settle` queue the receipt only when the outcome is `Paid` — not on every successful call?

   <details><summary>Answer</summary>

   `Paid` is the one call that actually changed the payment. A repeated webhook gets `AlreadySettled`: the receipt was queued by the first call, and queueing again would lean entirely on the `TaskID` dedupe. One queueing, at the moment of change, is the honest trigger.

   </details>

3. <!-- q: open id="3a1d559f-f567-40c7-9978-189c57f42e4a" -->
   What replaces `ClaimDue`, the sender loop's leasing and ticking, once webhooks are jobs? What stays in Postgres, and why?

   <details><summary>Answer</summary>

   asynq does the timing, the claiming and the retries: one worker takes a job at a time, `RetryDelayFunc` gives webhooks their backoff, and the loop, ticker and lease code are deleted. `webhook_deliveries` stays as the **record** — what was sent, when, the last error, `gave_up_at` when the ErrorHandler sees a job fail for good — and an admin retry is just `DeliverWebhook` again.

   </details>

4. <!-- q: open id="f6fdd966-6fcb-4e4d-8a61-4c8f03c82d1c" -->
   The photo job finds the file gone, or undecodable. Retry, or not — and what does the code do instead? Why is this different from a failed email send?

   <details><summary>Answer</summary>

   Not: both wrap `asynq.SkipRetry`, so asynq archives the job at once. A missing or broken file will never fix itself, while a failed email send is usually "the provider is down for a minute" — exactly what retries are for. Hopeless failures stop; hopeful ones wait.

   </details>

5. <!-- q: open id="34d9d05c-93cd-4fea-82e9-40b46b7a781e" -->
   A cook uploads photo A, then a better photo B, while A's job is still queued. A's job finally runs and finishes. What stops it overwriting B's page?

   <details><summary>Answer</summary>

   `SetProcessedPhoto` updates only `WHERE id = $1 AND photo = $2` — the dish's current file must still be A. With B uploaded, the guard matches nothing and A's sizes are simply not linked. Jobs run late; late work must check it is still talking about the present.

   </details>

## Before moving on
<!-- bite: b8b205ad-5687-422c-964a-fbc2c5c94fb7 -->

The jobs are in use: a settled payment queues its receipt (and logs, rather than fails, if Redis is down), ready orders ride the queue instead of a hand-made loop, and photos are re-encoded in the background while the original shows instantly. Every repeated or late job here has been asked what "twice" costs.

One kind of work still has no home: things that should happen later, and on a timetable — the hourly check on stuck payments, the nightly cleanup. That is the scheduler, next.

**Next:** [[backend/frameworks/net-http/05-what-real-products-need/041-background-jobs-3|Background Jobs and Queues 3: A Scheduler You Can Trust]]. Lagos time, one scheduler however many workers, polite shutdown, and the sweeper that closes the Postgres–Redis gap.

## Related
<!-- bite: 7c9bb957-6c7d-41ae-928a-c0af9493b6a2 -->

- [[backend/frameworks/net-http/05-what-real-products-need/039-background-jobs-1|Previous: Background Jobs and Queues 1: Queues and a Worker]]
- [[backend/frameworks/net-http/05-what-real-products-need/041-background-jobs-3|Next: Background Jobs and Queues 3: A Scheduler You Can Trust]]
- [[backend/frameworks/net-http/05-what-real-products-need/038-payments-and-webhooks-3|Payments and Webhooks 3]] — the sender loop this part deletes
- [[backend/frameworks/express/05-what-real-products-need/039-background-jobs-2|The same lesson in Express]] — BullMQ processors and their failure choices

## About this lesson
<!-- bite: 3f1bd363-c9ba-410e-96ee-190527570c0e -->

- **Not run yet:** brought to the standard on 2026-12-11 (question line, picture, tagged quiz) without running the code again.
- **Level:** Intermediate to Advanced. Lesson 40, part 2 of 3 on background jobs, in [[backend/frameworks/net-http/index|net/http]]. Covers using jobs safely: queueing receipts only on `Paid` and logging queueing failures, replacing the hand-made webhook sender loop with the queue while keeping Postgres as the record, and processing photos in the background — re-encoded with no metadata, hopeless failures skipped, and late results guarded by file name. Written for Go 1.24 or later, asynq and `golang.org/x/image/draw`.
- **History:** split from the old lesson *Background Jobs and Queues* on 2026-12-10 without re-checking; brought to the standard on 2026-12-11. Its project tree, mistakes and practice stay in [[backend/frameworks/net-http/05-what-real-products-need/041-background-jobs-3|Background Jobs and Queues 3]].
