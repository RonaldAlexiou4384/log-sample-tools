# log-sample-tools

Sample repetitive log lines while always keeping the first and last.

```python
from log_sample_tools import sample_lines, sample_text

lines = [f"event {i}" for i in range(100)]
print(sample_lines(lines, max_middle=3))
# ['event 0', 'event 32', 'event 64', 'event 96', 'event 99']

print(sample_text("a\nb\nc\nd\ne\nf\ng\n", max_middle=2))
# a
# c
# e
# g
```

## Why this exists

A log file with thousands of near-identical lines is hard to skim. The useful
parts are usually the first line (where the event starts) and the last line
(where it ends or fails). The middle is repetition.

The trade-off: sampling is positional, not content-based. We keep the first and
last lines and then keep every `k`-th line from the middle, where `k` is chosen
so the middle contributes at most `max_middle` lines. This is deterministic and
format-agnostic. A content-based sampler would collapse distinct messages and
hide the very repetition you may want to see the shape of.

## API

- `sample_lines(lines, max_middle=5) -> list[str]`
- `sample_text(text, max_middle=5) -> str`

If the input has at most `max_middle + 2` lines, every line is returned. The
first and last lines are always present. `max_middle=0` keeps only the ends.
A negative `max_middle` raises `ValueError`.

`sample_text` preserves a trailing newline if the input had one, so the result
can be concatenated with more output without merging two records.

## The awkward edge

When `max_middle` is greater than zero but the middle length is not divisible
by the chosen step, the last middle line may not be kept. Only the first and
last lines are guaranteed. If you need every distinct message type, this is not
the tool for that.

## Design notes

The window stores values eagerly rather than keeping running aggregates. Running
sums drift with floating point over long streams, and recomputing from a small
buffer is cheap enough that the drift is not worth the speed.

## Performance

The window keeps a bounded buffer, so `push` is constant time and memory does not
grow with the length of the stream. `peak` and `trough` are linear in the window
size, which is the trade that keeps `push` cheap.

