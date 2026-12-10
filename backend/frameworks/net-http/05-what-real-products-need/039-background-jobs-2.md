---
id: 27613192-f70c-4a8c-816c-fab70639aecd
---

# Background Jobs and Queues 2: Using Jobs Safely

**This lesson carries on from [[backend/frameworks/net-http/05-what-real-products-need/038-background-jobs-1|Background Jobs and Queues 1: Queues and a Worker]].**

## Step 4: using the jobs
<!-- bite: c7545ad4-de9e-4ddc-9bc0-5aaa3b83b11e -->

**Receipts.** In the payments service's `Settle`, from lesson 17:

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

**Webhooks.** `Deliveries.Enqueue` now returns the new row's ID, and the orders adapter from lesson 17 queues the job right after writing the row:

```go
id, err := deliveries.Enqueue(ctx, okadaURL, "order.ready", payload)
if err != nil {
	return err
}
return jobClient.DeliverWebhook(ctx, id)
```

Delete lesson 17's `Sender.Run`, `RunOnce`, `ClaimDue` and the `go sender.Run(...)` line in `run`. asynq now does the timing and the retries, and makes sure two workers never take the same job. `webhook_deliveries` stays as our **record** of every webhook: what was sent, when it was delivered, the last error. An admin's "retry" button just calls `DeliverWebhook(ctx, id)` again.

When a webhook fails for good, `Deliver` can't know it was the last try, but the error handler can. In the worker's `ErrorHandler`, for a `webhook:deliver` that failed for good, set `gave_up_at` on the row, so the sweeper in step 7 leaves it alone.

**Photos.** In lesson 14's upload handler, after `SetPhoto`:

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

(`square` is the same with a crop first; write it in the practice. `writeJPEG` creates the file through the `os.Root` from lesson 14 and calls `jpeg.Encode` with the quality given.)

Three things are going on:

1. **Re-encoding.** `image.Decode` turns the file into plain pixels, and `jpeg.Encode` writes a brand-new file from them. Anything hidden in the original (lesson 14's worry) doesn't survive that, and neither does the metadata, including the GPS location phones put in photos: Go's encoder writes none. (Go's decoder also ignores the phone's "this photo is sideways" note, so some phone photos come out on their side. Reading that note needs a small EXIF library; it's a practice item.)
2. **`asynq.SkipRetry` for hopeless failures.** A file that won't decode will never decode, and a file that's gone won't come back. Fail now, no retries.
3. **`SetProcessedPhoto(ctx, dishID, fileName, large, thumb)` checks the file name.** Its SQL is `UPDATE dishes SET photo_large = $3, photo_thumb = $4 WHERE id = $1 AND photo = $2`. If the cook uploaded a *newer* photo while this job was running, the old job's result doesn't overwrite it. Jobs run late, and late work must not undo newer work.

Until the job finishes, the menu shows the original photo; after, v2's presenter adds `photoLargeUrl` and `thumbnailUrl`. Ada never waits for any of it.

**Next:** [[backend/frameworks/net-http/05-what-real-products-need/040-background-jobs-3|Background Jobs and Queues 3: A Scheduler You Can Trust]].

## About this lesson
<!-- bite: 58eaeba7-bc16-40d4-ae62-c8a989ad992b -->

Part 2 of 3 of the old lesson *Background Jobs and Queues*, split on 2026-12-10 without re-checking the content. Its quiz, practice and project tree are in [[backend/frameworks/net-http/05-what-real-products-need/040-background-jobs-3|Background Jobs and Queues 3: A Scheduler You Can Trust]] until it is brought to the standard.
