# Nexora POS v5.0 — Multi-Shop, Multi-Branch & Live Multi-Device Sync

Enterprise-grade Point of Sale, Udhaar/Receivables Ledger, Inventory, Multi-Branch Stock Transfers, WhatsApp PNG Receipts, and Conflict-Free Multi-Device Cloud Sync — designed for smooth **Android APK** and **Windows Desktop EXE** use.

## What's New in v5.0
1. **Multi-Shop Workspaces (Alag-Alag Shops):** Create and switch between completely isolated shops (each with its own unique `Shop ID`, local storage/disk file, and separate cloud sync file/row).
2. **True Live Multi-Device Sync (PC + Multiple Mobiles — Same Data, No Overwrite):**
   - **Smart Record-Level Merge Engine** preserves simultaneous bills, payments, and stock updates from multiple devices without overwriting each other.
   - Supports **Smart-Merge Google Apps Script v2** (free Gmail Drive bridge with `LockService`, `Shop ID` isolation, and Secret Sync Key) AND **Supabase Live Cloud** (optional instant PostgreSQL sync).
   - Automatic background pull-and-merge every 12 seconds + auto-push after every bill/change + offline reconnect sync.
3. **Full Multi-Branch Support (1 Owner, Different Branches):**
   - Per-branch **Address, Phone, and Receipt Footer** automatically printed on thermal & WhatsApp receipts.
   - **Branch Filter** in Dashboard/Reports (Revenue, Net Profit, Product-Wise Profit, Stock Alerts, Expenses) and Sales History.
   - 1-tap Branch Switcher right in the Mobile Header & POS Bar.
4. **Mobile-First Smooth UX:**
   - Thumb-friendly **Bottom Navigation Bar** (POS, Udhaar, Stock, Reports, More).
   - **Floating Mobile Cart Bar + Slide-Up Cart Sheet** so billing on a phone is effortless.
   - Touch-optimized tap targets, bottom-sheet modals, safe-area support, and Hold/Park Bill support.
5. **Data Safety & Accounting Fixes:**
   - **Windows EXE Disk Storage (`%LOCALAPPDATA%\NexoraPOS`)** + **IndexedDB** on Mobile/Web so data never vanishes on port changes or cache clears.
   - **Sale Return Fix:** Confirmation prompt + automatic customer udhaar balance reversal & ledger `RETURN` entry.
   - **HTML Escaping (`esc()`)** across dynamic renders to prevent broken UI/XSS.

## GitHub Actions Builds
Push to `main` (or run manually in the **Actions** tab) to automatically build:
- `Nexora-POS-v5.0-Windows-EXE` (`Nexora_POS_v5.exe`)
- `Nexora-POS-v5.0-Android-APK` (`Nexora_POS_v5.0.apk`)
