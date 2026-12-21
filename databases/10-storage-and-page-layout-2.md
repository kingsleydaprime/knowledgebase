---
id: 446d8487-fe4c-4414-9554-6a6c2f479648
---

# Storage and Page Layout 2: Lab: Building a Page

**A slotted page is the fixed-size block a database stores rows in, with a slot directory pointing to where each row sits.**

## Before you start
<!-- bite: 74cb27c1-e778-4732-882c-dcc9cae0ff96 -->

You should have read [[databases/09-storage-and-page-layout-1|09 — Storage and Page Layout 1: Pages and What Fits in Them]], which covered why databases store everything in fixed-size pages, what sits inside one, and working out what fits. This lesson carries straight on from it.

## What a slotted page is
<!-- bite: 8a53b6bc-798b-44fd-b03b-e03359812f74 -->

Storage and Page Layout 1 worked pages out on paper. Can you build one in code and make it tidy up after deletes?

## Lab — build the page before building the database
<!-- bite: 0943992a-a9f2-4da5-a23e-5312778aabde -->

**Runnable example:** save this block as `page_lab.py` in a scratch directory and run `python3 page_lab.py`. It uses only memory; it does not read or modify a database.

This is deliberately a model: header and slot bytes are reserved in the capacity calculation, but their actual values live in Python attributes. It is **not a serialised database page**. Dumping `data` to a file would lose the metadata needed to read it back.

```python
class SlottedPage:
    HEADER_SIZE = 8
    SLOT_SIZE = 4

    def __init__(self, size=64):
        if size < self.HEADER_SIZE:
            raise ValueError("page is smaller than its header")
        self.data = bytearray(size)
        self.slots = []
        self.free_end = size

    @property
    def free_start(self):
        return self.HEADER_SIZE + self.SLOT_SIZE * len(self.slots)

    @property
    def free_bytes(self):
        return self.free_end - self.free_start

    def insert(self, payload):
        if not isinstance(payload, bytes) or not payload:
            raise ValueError("payload must be non-empty bytes")
        needed = self.SLOT_SIZE + len(payload)
        if needed > self.free_bytes:
            raise ValueError("page full: need a slot as well as record bytes")

        offset = self.free_end - len(payload)
        self.data[offset:self.free_end] = payload
        self.slots.append((offset, len(payload)))
        self.free_end = offset
        return len(self.slots) - 1

    def read(self, slot_id):
        if not 0 <= slot_id < len(self.slots):
            raise KeyError(slot_id)
        entry = self.slots[slot_id]
        if entry is None:
            raise KeyError(slot_id)
        offset, length = entry
        return bytes(self.data[offset:offset + length])

    def delete(self, slot_id):
        self.read(slot_id)  # Validate before changing the directory.
        self.slots[slot_id] = None


if __name__ == "__main__":
    page = SlottedPage()
    alice = page.insert(b"Alice")
    bob = page.insert(b"Bob")
    assert (alice, bob) == (0, 1)
    assert page.slots == [(59, 5), (56, 3)]
    assert page.free_bytes == 40
    assert page.read(bob) == b"Bob"

    page.delete(alice)
    assert page.free_bytes == 40
    assert page.read(bob) == b"Bob"
    print("page_lab: insert, read and delete checks passed")
```

Expected output:

```text
page_lab: insert, read and delete checks passed
```

## Lab: connecting the implementation to the picture
<!-- bite: 5d9e3b88-8241-4d26-a32c-8f4c1c9efd42 -->

### Connect the implementation to the picture

- `free_start` is derived from the number of slots, including deleted ones. This model never reuses or renumbers a slot.
- `free_end` is the left edge of the record region. Insertion subtracts the payload length to grow that region leftwards.
- The capacity check happens **before mutation**. A failed insertion must leave existing records readable and boundaries unchanged.
- `read` follows the slot entry. It does not assume that records are stored in slot order.
- `delete` removes the reference, not the bytes. It creates a hole but does not move the free-space boundary. Deleting is not secure erasure.

## Lab: the model's invariants
<!-- bite: 89b0a200-b64d-4ff3-a57f-40720e2ac588 -->

The model's invariants—facts that every operation must preserve—are:

```text
HEADER_SIZE <= free_start <= free_end <= len(data)
Every live slot points to its own valid, non-overlapping record range.
A surviving record keeps its slot ID even if its bytes move.
```

## Lab: guided change — observe fragmentation
<!-- bite: 5dc2fe20-f3cd-4647-bcfc-84fc2e0b7353 -->

### Guided change: observe fragmentation

Add a third record, `b"Cara"`, after deleting Alice but before compaction. Predict its slot, byte offset, and remaining contiguous space before running your change.

You should obtain slot 2 at offset 52 and 32 contiguous free bytes. Alice's five-byte hole is still unusable by this simple insertion routine. Sketch the page to explain where the other unused bytes are.

## Lab: independent implementation: `compact()`
<!-- bite: b1f28cb6-3ae1-4b70-8d92-a18fe516f19e -->

### Independent implementation: `compact()`

Close the worked implementation after studying it. First reconstruct `insert` and `read` from the diagram. Then reopen your own file and add a `compact(self)` method using this contract:

- Keep every live record's bytes and slot ID unchanged.
- Keep deleted entries as `None`; do not shorten or reorder the slot directory.
- Pack live records against the end of the page and update their slot offsets.
- Set `free_end` so all reclaimed payload space is in the central free region.
- Leave `free_start` unchanged. Compacting twice must preserve records and free-space size.
- Empty pages and pages whose records have all been deleted must work.

Packing order is your choice. Aim for a clear implementation using temporary storage, not in-place byte juggling. This lab has no concurrency, transactions, automatic compaction, slot reuse, or durability; do not add them yet.

## Lab: checking `compact()` with `test_page_lab.py`
<!-- bite: 712cb05d-62c8-4f41-936a-98b24ef8e9fd -->

**Exercise checks:** save this separate block as `test_page_lab.py` alongside your implementation, then run `python3 test_page_lab.py`. It requires your new method; the worked example alone is not expected to pass it.

```python
from page_lab import SlottedPage


def expect_error(error, action):
    try:
        action()
    except error:
        return
    raise AssertionError(f"expected {error.__name__}")


def check_layout(page):
    assert page.HEADER_SIZE <= page.free_start <= page.free_end <= len(page.data)
    occupied = set()
    for entry in page.slots:
        if entry is None:
            continue
        offset, length = entry
        assert page.free_end <= offset < offset + length <= len(page.data)
        positions = set(range(offset, offset + length))
        assert not occupied.intersection(positions)
        occupied.update(positions)
    assert len(occupied) == len(page.data) - page.free_end


page = SlottedPage()
alice = page.insert(b"Alice")
bob = page.insert(b"Bob")
page.delete(alice)
page.compact()
assert page.slots[alice] is None
assert page.read(bob) == b"Bob"
assert page.free_start == 16
assert page.free_end == 61
assert page.free_bytes == 45
expect_error(KeyError, lambda: page.read(alice))
expect_error(KeyError, lambda: page.read(-1))
expect_error(KeyError, lambda: page.read(99))
check_layout(page)

before = (bytes(page.data), list(page.slots), page.free_end)
expect_error(ValueError, lambda: page.insert(b"x" * 42))
assert (bytes(page.data), page.slots, page.free_end) == before

large = page.insert(b"x" * 41)
assert large == 2
assert page.free_bytes == 0
assert page.read(bob) == b"Bob"
assert page.read(large) == b"x" * 41
page.compact()
assert page.free_bytes == 0
assert page.read(bob) == b"Bob"
assert page.read(large) == b"x" * 41
check_layout(page)

for slot_id in (bob, large):
    page.delete(slot_id)
page.compact()
assert page.slots == [None, None, None]
assert page.free_end == 64
assert page.free_bytes == 44  # The three directory entries still occupy space.
check_layout(page)

empty = SlottedPage()
empty.compact()
assert empty.free_bytes == 56
check_layout(empty)

mixed = SlottedPage(96)
ids = [mixed.insert(value) for value in (b"a", b"bravo", b"cc", b"delta")]
mixed.delete(ids[1])
for _ in range(2):
    mixed.compact()
    assert [mixed.read(ids[i]) for i in (0, 2, 3)] == [b"a", b"cc", b"delta"]
    assert mixed.slots[ids[1]] is None
    assert mixed.free_bytes == 64  # 96 - header 8 - slots 16 - live bytes 8.
    check_layout(mixed)

print("test_page_lab: compaction checks passed")
```

Expected output after a correct implementation: `test_page_lab: compaction checks passed`.

## Lab: hints for `compact()`
<!-- bite: 5a25bd78-f849-4795-9a74-e2f8905be8cb -->

### Hints — only after an attempt

1. Collect `(slot_id, payload)` for every live entry **before** moving any bytes. Otherwise an early write could overwrite a record you have not copied yet.
2. Start a new write boundary at `len(self.data)`. For each saved payload, subtract its length, write it there, and replace that slot's offset/length pair.
3. Do not rebuild the directory with only live entries: that would silently change slot IDs.
4. If the all-deleted test reports 56 free bytes, you probably removed the directory entries. Only the fresh empty page has 56; the page with three deleted entries has 44.

**Done when:** the checks pass, you can trace a new insertion/deletion/compaction sequence on paper, and you can explain why stable slot IDs require updating directory entries rather than callers. Add your own test with adjacent deletions and a rejected insertion before calling the lab complete.

## Check your understanding
<!-- bite: fcffc51a-b01b-4d48-b1f4-c3055bcaa6fb -->

Attempt these without the note, then compare your reasoning with the answers.

1. <!-- q: open id="543eab19" -->
   After compaction, why must slot 1 remain slot 1 even if slot 0 was deleted?

   <details><summary>Answer</summary>

   Callers hold slot IDs. Renumbering slots would make those references point to another record or to an invalid entry. Change the byte offset inside the slot instead.

   </details>

## Before moving on
<!-- bite: 4bed6973-88a4-42ab-95fb-5690e973739b -->

You can build a teaching page and compact it. **Next:** [[databases/11-storage-and-page-layout-3|11 — Storage and Page Layout 3: The Buffer Pool and Column Storage]], which covers how pages are kept in memory and why some databases store columns, not rows.

## Related
<!-- bite: 7c81a281-7ffa-4e2e-994a-42f549060615 -->

- Previous: [[databases/09-storage-and-page-layout-1|09 — Storage and Page Layout 1: Pages and What Fits in Them]] — why databases store everything in fixed-size pages, what sits inside one, and working out what fits.
- [[databases/12-b-trees-and-indexes-1/index|B-Trees and Indexes]] — the structure built on these pages
- [[databases/15-lsm-trees-1|LSM Trees]] — the write-optimised alternative
- [[computer-architecture/09-the-memory-hierarchy|The Memory Hierarchy]] — the same argument, one level down
- [[databases/index|Databases map]]

## About this lesson
<!-- bite: d2df1388-822a-4ad8-bd89-b783b176a33f -->

**Level:** Intermediate → Advanced. **Covers:** Building a teaching page in Python, watching fragmentation happen, and writing `compact()` yourself.
