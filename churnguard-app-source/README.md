# ChurnGuard — Customer Churn Prediction

Aplikasi prediksi churn pelanggan Telecom menggunakan MLP PyTorch yang dilatih di notebook Google Colab.

## Arsitektur
- `frontend/`: Next.js UI (deploy ke Vercel).
- `backend/`: FastAPI + PyTorch + scikit-learn (deploy ke Render atau layanan Python sejenis).
- Model `.pth` dan preprocessor `.joblib` disimpan di `backend/artifacts/` saat sudah diunduh dari Colab.

> Vercel menjalankan frontend Next.js. Model PyTorch dijalankan oleh backend Python; jangan mencoba menjalankan PyTorch langsung di Vercel.

## 1. Siapkan artefak model
Salin file hasil download Colab berikut ke `backend/artifacts/`:
- `churn_model.pth`
- `churn_preprocessor.joblib`

Pastikan `backend/churn_features.py` dan `backend/churn_torch.py` tetap ada. File `.pth` dan preprocessor belum disertakan karena belum diterima di percakapan ini.

## 2. Jalankan backend
```bash
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload
```
Backend berjalan di `http://localhost:8000`. Dokumentasi API: `http://localhost:8000/docs`.

## 3. Jalankan frontend
```bash
cd frontend
npm install
# buat file .env.local:
# NEXT_PUBLIC_API_URL=http://localhost:8000
npm run dev
```
Buka `http://localhost:3000`.

## 4. Deploy
1. Push seluruh folder proyek ke GitHub.
2. Deploy `backend/` ke Render sebagai Web Service:
   - Build command: `pip install -r requirements.txt`
   - Start command: `uvicorn main:app --host 0.0.0.0 --port $PORT`
   - Tambahkan environment variable `FRONTEND_ORIGIN` berisi URL frontend.
3. Deploy `frontend/` ke Vercel dengan Root Directory `frontend`.
4. Tambahkan `NEXT_PUBLIC_API_URL` di Vercel dengan URL backend Render, lalu redeploy.
5. Tambahkan URL Vercel ke `FRONTEND_ORIGIN` di backend.

## Input model
15 fitur numerik dan 2 fitur kategori: International plan dan Voice mail plan. Kolom State dan Area code tidak digunakan oleh MLP sesuai notebook.

## Catatan
File model merupakan artefak hasil training. Jangan commit dataset pribadi atau credential. Jika ukuran model terlalu besar untuk GitHub, gunakan Git LFS atau penyimpanan artefak dan sesuaikan path pemuatan.
