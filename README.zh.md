[English](README.md) | [繁體中文](README.zh.md)

# ui-audit

審查並修復現有前端程式碼，涵蓋四個領域：UI 品質基準、無障礙功能、SEO 元資料和動畫效能。

## 概述

此技能系統性地審查前端程式碼，以識別和修復品質問題。它補充 frontend-design（建立）與聚焦的審查/修復。

## 審查領域

### 基準 UI
- 使用可存取的原始元件（Radix、React Aria、Base UI）
- 所有僅圖示按鈕都有 `aria-label`
- `h-dvh` 而非 `h-screen`，尊重 `safe-area-inset`
- 無多餘的漸層、發光效果或紫色/彩虹調色盤

### 無障礙功能
按影響優先級修復 a11y 違規：
- **P1**：所有互動元素的可存取名稱
- **P2**：完整的鍵盤存取（Tab、Escape、方向鍵）
- **P3**：焦點管理（陷阱、恢復、SPA 路由）
- **P4**：語義 HTML（原生元素、標題層級結構）

### 元資料
確保正確的 SEO 和社交分享元資料：
- **P1**：沒有重複的 title/description/canonical 標籤
- **P2**：每頁都有 60 個字元以內的唯一 `<title>`
- **P3**：Canonical URL 匹配首選 URL 格式

### 動畫效能
使用渲染管線意識修復動畫卡頓：
- **P1**：絕不在大型表面上動畫佈局屬性
- **P2**：預設使用 `transform` + `opacity`（僅合成器）

## 授權

標準使用權。
