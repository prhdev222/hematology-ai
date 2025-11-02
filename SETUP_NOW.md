# 🚀 Setup ตอนนี้ (สมัครเรียบร้อยแล้ว!)

## ✅ สิ่งที่สมัครแล้ว
- ✅ Hugging Face Account
- ✅ Supabase Account  
- ✅ Cloudinary Account

---

## 📋 ทำตามขั้นตอนนี้ (30 นาที)

### **⏱️ ขั้นตอนที่ 1: Setup Supabase (10 นาที)**

#### 1. สร้าง Project:
1. ไปที่ [app.supabase.com](https://app.supabase.com)
2. **New Project** → ตั้งชื่อ → สร้าง
3. รอ 2-3 นาทีให้ project พร้อม

#### 2. Setup Database:
1. ไปที่ **SQL Editor** (เมนูซ้าย)
2. เปิดไฟล์ `supabase_setup.sql`
3. Copy ทั้งหมด → Paste ใน SQL Editor
4. กด **Run**
5. ✅ ควรเห็น **Success**

#### 3. Setup Storage:
1. ไปที่ **Storage** (เมนูซ้าย)
2. **New bucket** → ชื่อ: `images` → **Public** ✅
3. **Create bucket**

#### 4. Copy API Keys:
1. ไปที่ **Settings** (⚙️) → **API**
2. Copy:
   - **Project URL** (เก็บไว้)
   - **anon public** key (เก็บไว้)

---

### **⏱️ ขั้นตอนที่ 2: Setup Cloudinary (5 นาที)**

1. ไปที่ [cloudinary.com/console](https://cloudinary.com/console)
2. ไปที่ **Dashboard**
3. Copy:
   - **Cloud name** (เก็บไว้)
   - **API Key** (เก็บไว้)
   - **API Secret** (เก็บไว้)

---

### **⏱️ ขั้นตอนที่ 3: Setup Hugging Face Space (10 นาที)**

#### 1. สร้าง Space:
1. ไปที่ [huggingface.co/spaces](https://huggingface.co/spaces)
2. **Create new Space**
3. ตั้งค่า:
   - Name: `hematology-ai`
   - SDK: **Streamlit**
   - Visibility: **Public**
   - Hardware: **CPU basic**
4. **Create Space**

#### 2. Setup Environment Variables:
1. ใน Space → **Settings** → **Variables and secrets**
2. เพิ่ม:

```
SUPABASE_URL=<paste จาก Supabase>
SUPABASE_KEY=<paste จาก Supabase>
SUPABASE_STORAGE_BUCKET=images
CLOUDINARY_CLOUD_NAME=<paste จาก Cloudinary>
CLOUDINARY_API_KEY=<paste จาก Cloudinary>
CLOUDINARY_API_SECRET=<paste จาก Cloudinary>
```

3. **Save** → Space จะ restart

#### 3. Upload Code:

**Option A: GitHub (แนะนำ):**
1. Push code ไป GitHub
2. ใน Space → **Settings** → **Repository**
3. Connect GitHub repository

**Option B: Upload Files:**
1. ใน Space → **Files and versions**
2. Upload:
   - `app.py`
   - `streamlit_app.py`
   - `requirements_spaces.txt`
   - `README.md`
   - `supabase_config.py`
   - `cloudinary_config.py`
   - `configs/` folder
   - `src/` folder

---

### **⏱️ ขั้นตอนที่ 4: ทดสอบ (5 นาที)**

1. เปิด Space URL
2. ตรวจสอบ:
   - ✅ เห็น "✅ MONAI AI model loaded successfully!"
   - ✅ เห็น "💾 Using Cloudinary for storage"
3. Upload รูปภาพ → ทดสอบ

---

## ✅ Checklist

- [ ] ✅ Supabase: Project, Database, Storage setup แล้ว
- [ ] ✅ Cloudinary: API keys copy แล้ว
- [ ] ✅ Hugging Face: Space, Environment Variables, Code upload แล้ว
- [ ] ✅ ทดสอบ app ทำงานได้

---

## 📝 เอกสารเพิ่มเติม

- `SETUP_STEP_BY_STEP.md` - คู่มือแบบละเอียด
- `CHECKLIST_SETUP.md` - Checklist
- `API_KEYS_TEMPLATE.md` - Template สำหรับเก็บ keys

---

**เริ่มทำขั้นตอนที่ 1 เลยค่ะ! 🚀**

