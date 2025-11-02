# 🚀 คู่มือ Deploy โปรเจกต์ Hematology AI ขึ้น Web ภายนอก

## 📋 สรุปความเป็นไปได้

### ✅ **ทำได้ แต่มีข้อจำกัดบางประการ**

โปรเจกต์นี้ใช้ **Streamlit** (ไม่ใช่ Flask) และมี dependencies หนักมาก (PyTorch, MONAI) ซึ่งต้องพิจารณาเรื่อง **resources** และ **cost**

---

## 🎯 ทางเลือกการ Deploy

### 1. **Streamlit Cloud** (แนะนำสำหรับ Streamlit)

**ข้อดี:**
- ✅ **ฟรี** สำหรับ public repositories
- ✅ รองรับ Streamlit โดยตรง
- ✅ Deploy ง่าย (connect GitHub → auto deploy)
- ✅ **512MB RAM, 1 CPU core** (พอสำหรับ inference)
- ✅ Unlimited bandwidth

**ข้อจำกัด:**
- ⚠️ **ไม่รองรับการ train โมเดล** (resource ไม่พอ)
- ⚠️ ใช้ได้แค่ **inference** (วิเคราะห์รูปภาพ)
- ⚠️ Storage จำกัด (ต้องใช้ external storage)

**เหมาะสำหรับ:**
- ✅ Web app สำหรับใช้งาน AI inference
- ✅ เก็บรูปภาพและข้อมูลใน external storage
- ❌ **ไม่เหมาะ** สำหรับ training โมเดล

**Cost:** **ฟรี** (public repo) หรือ **$20/เดือน** (private repo)

---

### 2. **Vercel** (Flask/FastAPI)

**ข้อดี:**
- ✅ **ฟรี** สำหรับ hobby plan
- ✅ Deploy ง่าย (GitHub integration)
- ✅ Fast CDN
- ✅ 100GB bandwidth/เดือน (ฟรี)

**ข้อจำกัด:**
- ❌ **Serverless functions** จำกัด **10 วินาที** execution time
- ❌ **ไม่รองรับ PyTorch/MONAI** (ขนาดใหญ่เกินไป)
- ❌ ต้อง refactor เป็น **FastAPI** หรือ **Flask** (เปลี่ยนจาก Streamlit)
- ❌ ต้องแยก **AI inference** ไปที่ server อื่น

**เหมาะสำหรับ:**
- ✅ Frontend/API layer
- ❌ **ไม่เหมาะ** สำหรับ AI inference

**Cost:** **ฟรี** (hobby) หรือ **$20/เดือน** (pro)

---

### 3. **Render** (แนะนำ)

**ข้อดี:**
- ✅ **ฟรี** สำหรับ starter plan
- ✅ รองรับ **Docker** และ **Python**
- ✅ **512MB RAM, 0.5 CPU** (พอสำหรับ inference)
- ✅ รองรับ **persistent storage**
- ✅ Auto SSL

**ข้อจำกัด:**
- ⚠️ **Sleep** เมื่อไม่มี traffic (ถ้าไม่ upgrade)
- ⚠️ ต้องใช้ **external storage** สำหรับรูปภาพ

**เหมาะสำหรับ:**
- ✅ Deploy Streamlit app
- ✅ AI inference
- ❌ **ไม่เหมาะ** สำหรับ training (resource ไม่พอ)

**Cost:** **ฟรี** (starter) หรือ **$7/เดือน** (starter with sleep disabled)

---

### 4. **Railway** (แนะนำ)

**ข้อดี:**
- ✅ **$5 free credit/เดือน**
- ✅ รองรับ **Docker** และ **Python**
- ✅ **1GB RAM, 1 CPU** (ดีกว่า Render)
- ✅ Auto SSL และ domain
- ✅ ไม่ sleep

**ข้อจำกัด:**
- ⚠️ Pay-as-you-go (ใช้เกิน $5 = จ่ายเพิ่ม)
- ⚠️ ต้องใช้ **external storage** สำหรับรูปภาพ

**เหมาะสำหรับ:**
- ✅ Deploy Streamlit app
- ✅ AI inference
- ✅ Production-ready

**Cost:** **$5 free credit/เดือน** แล้วจ่ายตามใช้

---

### 5. **Hugging Face Spaces** (แนะนำที่สุดสำหรับ AI)

**ข้อดี:**
- ✅ **ฟรี** และดีสำหรับ AI projects
- ✅ รองรับ **Streamlit** โดยตรง
- ✅ **16GB RAM, 4 CPU cores** (ดีมาก!)
- ✅ **50GB storage** (ฟรี!)
- ✅ GPU support (ถ้า upgrade)
- ✅ **Public** hosting ฟรี

**ข้อจำกัด:**
- ⚠️ Storage จำกัด (50GB) - ต้องใช้ external storage
- ⚠️ Public repository (ถ้าอยาก private ต้อง upgrade)

**เหมาะสำหรับ:**
- ✅ **AI inference**
- ✅ Streamlit apps
- ✅ Machine learning projects

**Cost:** **ฟรี** (public) หรือ **$9/เดือน** (private + GPU)

---

## 📦 เก็บรูปภาพ (Image Storage)

### 1. **Mega.nz** (ไม่แนะนำ)

**ข้อดี:**
- ✅ **20GB ฟรี**
- ✅ API สำหรับ upload/download

**ข้อจำกัด:**
- ❌ **Rate limiting** จำกัดมาก (5GB/วัน)
- ❌ **API จำกัด** สำหรับ free tier
- ❌ ไม่เหมาะสำหรับ production

**Cost:** **ฟรี** (20GB) แต่มีข้อจำกัดมาก

---

### 2. **Google Drive** (ไม่แนะนำ)

**ข้อดี:**
- ✅ **15GB ฟรี**
- ✅ API พร้อมใช้งาน

**ข้อจำกัด:**
- ❌ **API quota จำกัด** (1,000 requests/100 วินาที)
- ❌ **Rate limiting**
- ❌ ไม่เหมาะสำหรับ production

**Cost:** **ฟรี** (15GB) แต่มีข้อจำกัด

---

### 3. **Cloudinary** (แนะนำ)

**ข้อดี:**
- ✅ **25GB storage ฟรี**
- ✅ **25GB bandwidth/เดือน** ฟรี
- ✅ **Image optimization** อัตโนมัติ
- ✅ **CDN** ทั่วโลก
- ✅ **API** ดีมาก
- ✅ **Image transformations** (resize, crop, etc.)

**เหมาะสำหรับ:**
- ✅ Production-ready
- ✅ Medical images (รองรับการ optimize)

**Cost:** **ฟรี** (25GB) หรือ **$89/เดือน** (advance)

---

### 4. **Supabase Storage** (แนะนำที่สุด)

**ข้อดี:**
- ✅ **1GB ฟรี** (แต่ expand ได้ง่าย)
- ✅ **Auto-resize** images
- ✅ **CDN** ทั่วโลก
- ✅ **Row Level Security** (สำคัญสำหรับ medical data)
- ✅ **Database + Storage** ในที่เดียว
- ✅ **PostgreSQL** ฟรี

**เหมาะสำหรับ:**
- ✅ **Medical applications** (security ดี)
- ✅ Database + Storage ร่วมกัน

**Cost:** **ฟรี** (500MB database + 1GB storage) หรือ **$25/เดือน** (pro)

---

### 5. **AWS S3** (Production)

**ข้อดี:**
- ✅ **5GB storage ฟรี** (12 เดือนแรก)
- ✅ **20,000 GET requests/เดือน** ฟรี
- ✅ **Unlimited** scale
- ✅ **Production-ready**

**เหมาะสำหรับ:**
- ✅ Production applications
- ✅ Large-scale deployments

**Cost:** **ฟรี** (limited) แล้ว **$0.023/GB** ต่อเดือน

---

## 🗄️ Database แบบฟรี

### 1. **Supabase** (แนะนำที่สุด)

**ข้อดี:**
- ✅ **PostgreSQL ฟรี** (500MB)
- ✅ **1GB storage** ฟรี
- ✅ **Auto API** generation
- ✅ **Real-time** subscriptions
- ✅ **Row Level Security**
- ✅ **Dashboard** ดีมาก

**เหมาะสำหรับ:**
- ✅ **Medical applications** (security ดี)
- ✅ Database + Storage + Auth ในที่เดียว

**Cost:** **ฟรี** (500MB database) หรือ **$25/เดือน** (pro - 8GB database)

**ตัวอย่าง Schema:**
```sql
-- ตารางรูปภาพ
CREATE TABLE images (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    filename TEXT NOT NULL,
    label INTEGER,
    label_name TEXT,
    storage_path TEXT,
    upload_time TIMESTAMP DEFAULT NOW(),
    user_id TEXT
);

-- ตารางผลการวิเคราะห์
CREATE TABLE predictions (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    image_id UUID REFERENCES images(id),
    predicted_class INTEGER,
    confidence FLOAT,
    probabilities JSONB,
    step_results JSONB,
    created_at TIMESTAMP DEFAULT NOW()
);
```

---

### 2. **Neon** (PostgreSQL)

**ข้อดี:**
- ✅ **PostgreSQL ฟรี** (512MB)
- ✅ **Serverless** (auto-sleep)
- ✅ **Branching** (เหมือน Git)
- ✅ **Auto-scaling**

**เหมาะสำหรับ:**
- ✅ Development และ production
- ✅ PostgreSQL features

**Cost:** **ฟรี** (512MB) หรือ **$19/เดือน** (10GB)

---

### 3. **PlanetScale** (MySQL)

**ข้อดี:**
- ✅ **MySQL ฟรี** (5GB)
- ✅ **Serverless**
- ✅ **Branching**
- ✅ **Auto-scaling**

**เหมาะสำหรับ:**
- ✅ MySQL applications
- ✅ High-scale applications

**Cost:** **ฟรี** (5GB) หรือ **$29/เดือน** (100GB)

---

### 4. **MongoDB Atlas** (NoSQL)

**ข้อดี:**
- ✅ **MongoDB ฟรี** (512MB)
- ✅ **Serverless**
- ✅ **Document-based** (เหมาะสำหรับ JSON)

**เหมาะสำหรับ:**
- ✅ NoSQL applications
- ✅ JSON data storage

**Cost:** **ฟรี** (512MB) หรือ **$9/เดือน** (2GB)

---

## 🏗️ สถาปัตยกรรมแนะนำ

### **Option 1: Hugging Face Spaces + Supabase** (แนะนำที่สุด)

```
┌─────────────────┐
│  Hugging Face   │  ← Streamlit App (AI Inference)
│     Spaces      │     - 16GB RAM (ฟรี!)
│   (Streamlit)   │     - 50GB Storage
└────────┬────────┘
         │
         │ API Calls
         ▼
┌─────────────────┐
│    Supabase     │  ← Database + Image Storage
│                 │     - PostgreSQL (500MB ฟรี)
│  - PostgreSQL   │     - Storage (1GB ฟรี)
│  - Storage      │     - Row Level Security
└─────────────────┘
```

**Cost:** **ฟรีทั้งหมด!**

---

### **Option 2: Render + Supabase**

```
┌──────────────┐
│   Render     │  ← Streamlit App
│  (Python)    │     - 512MB RAM
└──────┬───────┘
       │
       │ API Calls
       ▼
┌──────────────┐
│   Supabase   │  ← Database + Storage
└──────────────┘
```

**Cost:** **ฟรี** (starter) หรือ **$7/เดือน** (no sleep)

---

### **Option 3: Railway + Cloudinary + Supabase**

```
┌──────────────┐
│   Railway    │  ← Streamlit App
│  (Docker)    │     - 1GB RAM
└──────┬───────┘
       │
       ├──────────────┐
       │              │
       ▼              ▼
┌──────────────┐  ┌──────────────┐
│  Cloudinary  │  │   Supabase   │
│   (Images)   │  │  (Database)  │
│  25GB ฟรี    │  │  500MB ฟรี   │
└──────────────┘  └──────────────┘
```

**Cost:** **$5 free credit/เดือน** แล้วจ่ายตามใช้

---

## 📝 ขั้นตอนการ Deploy (แบบย่อ)

### 1. **เตรียมข้อมูลและรูปภาพ**

**ใช้ Supabase Storage:**
- Upload รูปภาพ → เก็บ URL ใน database
- ใช้ Row Level Security เพื่อความปลอดภัย

**หรือใช้ Cloudinary:**
- Upload รูปภาพ → ได้ URL มา
- เก็บ URL ใน database

---

### 2. **Setup Database**

**ใช้ Supabase:**
```sql
-- สร้างตาราง
CREATE TABLE training_data (
    id UUID PRIMARY KEY,
    filename TEXT,
    label INTEGER,
    image_url TEXT,
    created_at TIMESTAMP
);
```

---

### 3. **Deploy Streamlit App**

**ใช้ Hugging Face Spaces:**
1. สร้าง repository บน GitHub
2. ไปที่ [huggingface.co/spaces](https://huggingface.co/spaces)
3. สร้าง Space → เลือก **Streamlit**
4. Connect GitHub → auto deploy

**หรือใช้ Render:**
1. สร้าง account ที่ render.com
2. New → Web Service
3. Connect GitHub → auto deploy

---

## ⚠️ ข้อจำกัดและข้อควรระวัง

### 1. **Resource จำกัด**
- **Free tier** จำกัด RAM/CPU → อาจช้า
- **ไม่เหมาะ** สำหรับ training (ต้องใช้ GPU)

### 2. **Storage จำกัด**
- **Free tier** จำกัด storage → ต้องใช้ external storage
- **ภาพใหญ่** → ต้อง optimize (resize, compress)

### 3. **Security**
- **Medical data** → ต้องมี **HTTPS** และ **authentication**
- **Row Level Security** สำคัญมาก

### 4. **Cost**
- **Free tier** พอสำหรับ **development/testing**
- **Production** อาจต้อง upgrade (ประมาณ $20-50/เดือน)

---

## 💰 สรุป Cost (แนะนำ)

### **Option 1: Hugging Face + Supabase** (ฟรี!)
- ✅ Hugging Face Spaces: **ฟรี**
- ✅ Supabase: **ฟรี** (500MB database + 1GB storage)
- **Total: 0 บาท/เดือน**

### **Option 2: Render + Supabase** ($7/เดือน)
- ✅ Render: **$7/เดือน** (no sleep)
- ✅ Supabase: **ฟรี**
- **Total: $7/เดือน** (≈ 250 บาท)

### **Option 3: Railway + Cloudinary + Supabase** (≈ $5-10/เดือน)
- ✅ Railway: **$5 free credit** แล้วจ่ายตามใช้
- ✅ Cloudinary: **ฟรี** (25GB)
- ✅ Supabase: **ฟรี**
- **Total: ≈ $5-10/เดือน** (≈ 175-350 บาท)

---

## ✅ สรุปคำแนะนำ

### **สำหรับ Development/Testing:**
👉 **Hugging Face Spaces + Supabase** (ฟรี!)

### **สำหรับ Production:**
👉 **Railway + Supabase** ($5-10/เดือน)
หรือ
👉 **Render + Supabase** ($7/เดือน)

---

## 🎯 ขั้นตอนต่อไป

ถ้าต้องการให้ช่วย:
1. ✅ Setup Supabase (database + storage)
2. ✅ Modify Streamlit app ให้ใช้ external storage
3. ✅ Deploy ไป Hugging Face Spaces หรือ Render
4. ✅ Setup authentication และ security

บอกได้เลยค่ะ! 😊

