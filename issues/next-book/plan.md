# next-book

## 1. My rule

Recommend one book, prioritizing books in progress over unread books. Within either group, select the earliest added book and use the highest ID to break timestamp ties. Duplicate entries are independent.

The command must be read-only, follow existing output conventions, and distinguish between an empty shelf and having no books left to read. Both cases return exit code 0.

Restricting simultaneous readings is outside the scope.

## 2. The alternative I rejected

I considered using list position to break timestamp ties. Although list position and ID order are equivalent under the current implementation, IDs are more resilient to storage reordering and preserve the intended insertion order.

I also rejected automatically starting the recommended book because a recommendation does not imply acceptance.

## 3. What it should answer (written before building)

1. Original shelf: Kindred (#2), because it is currently being read.
2. After finishing #2: The Fifth Season (#9), because it has the highest ID among the oldest unread books.
3. After finishing #9: Piranesi (#8), applying the same rule and treating duplicate entries independently.

## 4. What came out

**RED — Before implementation**

    python -m unittest tests.test_next
    Ran 9 tests in 1.442s
    FAILED (failures=9)

All nine tests failed because the command did not exist.

**GREEN — After implementation**

    python -m unittest tests.test_next
    Ran 9 tests in 1.448s
    OK

    python -m unittest
    Ran 22 tests in 3.365s
    OK

**Manual verification using a temporary copy of the reader's shelf**

    python -m shelf next
    #2 [reading] Kindred by Octavia E. Butler

    python -m shelf finish 2
    Finished #2 [done] Kindred by Octavia E. Butler

    python -m shelf next
    #9 [to-read] The Fifth Season by N. K. Jemisin

    python -m shelf finish 9
    Finished #9 [done] The Fifth Season by N. K. Jemisin

    python -m shelf next
    #8 [to-read] Piranesi by Susanna Clarke

All three recommendations matched my expectations.

**Hindsight**

Strengthened read-only testing and added separate coverage for missing and existing empty storage files. No production code changed.

    python -m unittest
    Ran 23 tests in 3.010s
    OK

Created follow-up issue #5 to evaluate restricting concurrent reading as an open product decision.