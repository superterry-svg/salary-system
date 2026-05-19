# 工資管理系統（Payroll System）

本專案是本地離線工資管理系統 MVP，包含 FastAPI 後端、SQLite 本地資料庫，以及 React + Vite 前端。

## 目前功能

- 員工管理
- 工資模板管理
- 每月工資輸入
- 工資公式計算
- 工資結果查詢
- Excel 匯入 / 匯出

## 技術

- Backend: FastAPI
- Database: SQLite
- Formula Engine: Python AST whitelist parser
- Frontend: React + Vite
- UI: Tailwind CSS
- Excel: openpyxl

## 啟動後端

```powershell
cd "C:\Users\super\Documents\工資管理系統（Payroll System）"
C:\Users\super\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000
```

API Docs:

```text
http://127.0.0.1:8000/docs
```

## 啟動前端

```powershell
cd "C:\Users\super\Documents\工資管理系統（Payroll System）\frontend"
npm install
npm run dev
```

Frontend:

```text
http://127.0.0.1:5173
```

## Excel 匯入格式

Payroll Excel 匯入第一列必須使用以下欄位名稱：

```text
employee_id, payroll_month, x, ot, bonus, night, loan, late, holiday, rate, extra, note
```

匯入規則：

- 支援批量新增 payroll inputs
- 預設不覆蓋已存在的 `employee_id + payroll_month`
- 只有 `confirm=true` 時才更新既有資料
- 匯入失敗列會回傳 row number 與錯誤原因

## 更新記錄

### v0.2.0 - Excel Import / Export

新增功能：

- 匯出指定月份 payroll Excel
- 匯出所有員工 Excel
- 匯出單一員工 Excel
- 從 Excel 批量匯入 payroll inputs
- 匯入錯誤列提示
- 前端新增員工匯出按鈕
- 前端新增 payroll 指定月份匯出按鈕
- 前端新增 payroll Excel 匯入按鈕

主要改動：

- 新增 `backend/app/services/excel.py`
- 新增 `backend/app/api/excel.py`
- 新增 `backend/app/schemas/excel.py`
- 新增 `frontend/src/services/excel.js`
- 更新員工頁、每月工資輸入頁、工資結果頁
- `requirements.txt` 新增 `openpyxl`
- 新增 Excel 功能 unittest

驗證：

- Backend unittest 通過
- Frontend production build 通過

### v0.1.0 - Payroll Calculation Flow API + React Frontend MVP

新增功能：

- SQLite 資料庫 schema
- 安全工資公式計算器
- 員工 CRUD API
- 工資模板 CRUD API
- 每月工資輸入 CRUD API
- 工資計算 API
- 工資結果查詢 API
- React + Vite 前端 MVP
- 深色模式中文 UI
- 表格式輸入與批量輸入

主要改動：

- 建立 `backend/app/api`
- 建立 `backend/app/services`
- 建立 `backend/app/schemas`
- 建立 `frontend/src/pages`
- 建立 `frontend/src/services`
- 建立 `frontend/src/hooks`
