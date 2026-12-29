---
title: CaloLens — Project Overview
status: active
phase: phase-01
created: 2026-12-27
updated: 2026-12-27
tags:
  - home
  - overview
  - calolens
dependencies: []
related_files:
  - README.md
  - AGENTS.md
verification_status: verified
---

# CaloLens — AI Nutrition & Food Scanner

> **"Chụp món ăn, hiểu dinh dưỡng."**

CaloLens là ứng dụng di động theo dõi dinh dưỡng tích hợp AI, ưu tiên ẩm thực Việt Nam và mở rộng được sang thực phẩm quốc tế. Người dùng có thể chụp một hoặc nhiều món ăn trong cùng một ảnh, xem ước lượng khẩu phần kèm khoảng sai số minh bạch, trả lời câu hỏi làm rõ của AI và lưu bữa ăn đã xác nhận vào nhật ký cá nhân (hỗ trợ offline).

## Mục tiêu cốt lõi

- Nhận diện nhiều món ăn trong cùng một bức ảnh (ưu tiên món Việt: cơm tấm, phở, bún, mì Quảng, bánh mì, đồ uống...).
- Phân vùng từng món ăn và ước lượng khối lượng ăn được kèm khoảng ước tính.
- Tra cứu dinh dưỡng từ nguồn dữ liệu có thể truy xuất (USDA FoodData Central, dữ liệu món Việt được phép sử dụng, nhãn sản phẩm xác minh, công thức người dùng).
- Tính năng lượng và macronutrients bằng động cơ tính toán xác định (`Decimal`), không để LLM tự bịa calo.
- Hỗ trợ quét mã vạch, OCR bảng dinh dưỡng, chế độ khách (SQLite/Drift) và đồng bộ Supabase.

## Bản đồ điều hướng Vault

| Khu vực | Tài liệu chính |
| --- | --- |
| Tổng quan & tiến độ | [[Development-Dashboard]] · [[Current-Progress]] · [[Next-Actions]] |
| Yêu cầu | [[Product-Requirements]] · [[User-Stories]] · [[Functional-Requirements]] · [[Non-Functional-Requirements]] · [[Acceptance-Criteria]] |
| Kiến trúc | [[System-Architecture]] · [[Mobile-Architecture]] · [[Backend-Architecture]] · [[AI-Architecture]] · [[Database-Architecture]] · [[Deployment-Architecture]] |
| Nghiên cứu AI | [[Food-Detection]] · [[Food-Segmentation]] · [[Portion-Estimation]] · [[Depth-Estimation]] · [[Vietnamese-Food-Dataset]] · [[Nutrition-Matching]] · [[Model-Evaluation]] · [[Experiment-Results]] |
| Cơ sở dữ liệu | [[ERD]] · [[Tables]] · [[Relationships]] · [[Security-Policies]] · [[Migration-History]] |
| API | [[Authentication-API]] · [[Food-Analysis-API]] · [[Nutrition-API]] · [[Meal-API]] · [[Statistics-API]] |
| UI/UX | [[Design-System]] · [[Color-Palette]] · [[Screen-Inventory]] · [[User-Flows]] · [[Components]] |
| Lộ trình 12 Phase | [[Phase-01]] → [[Phase-12]] |
| Kiểm thử | [[Test-Plan]] · [[Unit-Tests]] · [[Integration-Tests]] · [[AI-Evaluation]] · [[Bug-Tracker]] |
| Quyết định kiến trúc | [[ADR-001-Technology-Stack]] · [[ADR-002-AI-Pipeline]] · [[ADR-003-Database]] · [[ADR-004-Privacy]] |
| Nhật ký phiên | [[Session-Template]] · [[Session-001-Phase-01-Foundation]] |
| Triển khai | [[Environment-Setup]] · [[Deployment-Guide]] · [[Monitoring]] · [[Release-Checklist]] |
