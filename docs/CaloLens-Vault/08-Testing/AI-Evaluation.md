---
title: AI Evaluation Plan
status: draft
phase: phase-01
created: 2026-12-27
updated: 2026-12-27
tags:
  - testing
  - ai-evaluation
dependencies:
  - Model-Evaluation
related_files:
  - ai/configs/experiments.yaml
verification_status: pending
---

# AI Evaluation Plan

- Kiểm thử chất lượng ảnh đầu vào (mờ, thiếu sáng, cháy sáng, định dạng không hỗ trợ).
- Kiểm thử schema JSON lỗi / thiếu trường / confidence ngoài `[0, 1]`.
- Kiểm thử chống double-count món chính vs thành phần.
- Kiểm thử thực nghiệm khoa học E0–E14 theo giao thức seeds `0/1/2` và meal-level split trong [[Model-Evaluation]].

Liên kết: [[Experiment-Results]] · [[Test-Plan]]
