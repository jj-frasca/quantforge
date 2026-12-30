# ADR-592 — The pool cache notices rewrites that keep the old modified time

- **Status** Proposed; waits for Dot's review
- **Date** 2026-12-30
- **Deciders** Claude session #464; Dot found the fault
- **Corrects** [ADR-590](ADR-590-read-the-pool-once.md)

## Context

ADR-590 reads a pool file again when its modified time, size or inode changes. Dot showed two cases on invented files where that is not enough:

1. A record's strategy `sma` becomes `ema` in the same file, and the modified time is set back. The page keeps showing `sma`.
2. An empty pool `[]` becomes the unreadable `xx`, and the modified time is set back. The page keeps answering "no hunt yet" where a direct read fails.

Reading the code again gave two more. A file replaced while it is being read could be stored under the wrong stamp. A broken link in the
cross-sectional folder was skipped, though the store refuses a folder with an unexpected entry.

No wrong page was seen, and nothing in the project sets modified times back. The cache promises to equal the files, so it has to.

## Options considered

1. **Hash every file on each request.** The only full proof. It took 7 seconds for the 334 MB pool and 2.6 for the 92 MB one, on a busy
   computer, for each request. Refused for now.
2. **Remove the cache.** Brings back answers that take over 100 seconds.
3. **Add the change time and device, and check before and after each read.** Chosen. Programs can set the modified time but not the change time.

## Decision

- A stamp is device, inode, size, modified time and change time. A missing file or broken link has the stamp "none" and stays in the list.
- `read_stable` takes the stamps, reads, and takes them again. If they differ it tries again, three times at most, and then fails with
  `PoolChangingError`.
- For the research pool this happens at two levels. Each file's records are kept only if that file stood still while it was read. The list for the
  page is returned only if every file in the folder stood still during the whole read. So after a failed read, files that were read well stay
  in memory, and each is used again only while its own stamp still matches.
- An error during a read is passed on if the files stood still, and is never stored.
- The cross-sectional view uses the same function. It stamps the pieces' folder itself and every entry in it, so a plain file in the
  folder's place is noticed too. Dot found that case when reviewing this change.

## Consequences

- All three of Dot's cases, a replacement during a read, a half-written file and an unexpected folder entry are tests. Another test puts
  the pieces' folder in eight states and compares the view with a direct read each time.
- A stamp is not proof of equal content. Setting the computer's clock back, or writing to the disk below the file system, could still hide a change.
- Files copied or given new permissions without new content are read once more. That costs time, never a wrong answer.
- Checking 607 invented files twice took 0.1 seconds on the same busy computer.
- No number, order or rule on any page changes.
