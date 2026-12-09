# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/).

## [Unreleased]

## [0.1.1] - 2026-12-09

### Changed

- A byte that is not UTF-8 inside the range stops the read with exit 1 and
  `FILE is not UTF-8 text (line N)`, rather than printing as U+FFFD

## [0.1.0] - 2026-12-08

### Added

- `md-lines FILE START END` and `md-lines FILE L48-L62` print a range of lines,
  numbered as md-outline numbers them
- `md-lines` agent skill
- `md_lines(path, start, end)`, for a host to offer as a tool
- CI on GitHub Actions
