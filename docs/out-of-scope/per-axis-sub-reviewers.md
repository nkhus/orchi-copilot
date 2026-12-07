# Per-axis sub-reviewers

Orchi does not start a separate reviewer per review axis (Spec, Standards,
Tests, Simplicity).

## Why

One reviewer per axis plus the coordinating review cost five runs of the
strongest model per Epic. Keeping the axes apart matters, so a pass on one
cannot hide a failure on another, but separate sections in one report keep them
apart too.

## Instead

`orchi-reviewer` reviews all four axes itself, in separate sections, and marks
a shared cause as `same cause as …`.

## Decided in

- [nkhus/orchi#28](https://github.com/nkhus/orchi/pull/28), kept in this port
  ([nkhus/orchi-copilot#2](https://github.com/nkhus/orchi-copilot/issues/2)).
