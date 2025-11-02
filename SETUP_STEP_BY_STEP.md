# 🚀 Step-by-Step Setup Guide (สมัครเรียบร้อยแล้ว!)

## ✅ สิ่งที่สมัครแล้ว
- ✅ Hugging Face Account
- ✅ Supabase Account  
- ✅ Cloudinary Account

---

## 📋 ขั้นตอนที่ 1: Setup Supabase (10 นาที)

### **1.1 สร้าง Supabase Project**

1. ไปที่ [app.supabase.com](https://app.supabase.com)
2. กด **New Project**
3. ตั้งค่า:
   - **Name**: `hematology-ai` (หรือชื่อที่ต้องการ)
   - **Database Password**: ตั้งรหัสผ่าน (เก็บไว้!)
   - **Region**: เลือกใกล้ที่สุด (เช่น `Southeast Asia`)
4. กด **Create new project** → รอ 2-3 นาที

---

### **1.2 Setup Database**

1. ไปที่ **SQL Editor** (เมนูซ้าย)
2. กด **New query**
3. Copy เนื้อหาทั้งหมดจากไฟล์ `supabase_setup.sql`
4. Paste ลงใน SQL Editor
5. กด **Run** (หรือ `Ctrl+Enter`)
6. ✅ ควรเห็น **Success** - Database จะถูกสร้างอัตโนมัติ

---

### **1.3 Setup Storage**

1. ไปที่ **Storage** (เมนูซ้าย)
2. กด **New bucket**
3. ตั้งค่า:
   - **Name**: `images`
   - **Public bucket**: ✅ เปิด (Enable)
4. กด **Create bucket**
5. ✅ Storage bucket พร้อมใช้งาน

---

### **1.4 Get API Keys**

1. ไปที่ **Settings** (⚙️ ล่างซ้าย) → **API**
2. Copy ค่าเหล่านี้ (เก็บไว้):
   - **Project URL** → `SUPABASE_URL`
     ```
     https://xxxxxxxxxxxxxx.supabase.co
     ```
   - **anon public** key → `SUPABASE_KEY`
     ```
     eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
     ```
   - (ถ้าต้องการ) **service_role** key → `SUPABASE_SERVICE_KEY` (เก็บไว้ปลอดภัย)

---

## 📋 ขั้นตอนที่ 2: Setup Cloudinary (5 นาที)

### **2.1 Get API Keys**

1. ไปที่ [cloudinary.com/console](https://cloudinary.com/console)
2. ไปที่ **Dashboard**
3. Copy ค่าเหล่านี้ (เก็บไว้):
   - **Cloud name** → `CLOUDINARY_CLOUD_NAME`
     ```
     xxxxxx
     ```
   - **API Key** → `CLOUDINARY_API_KEY`
     ```
     123456789012345
     ```
   - **API Secret** → `CLOUDINARY_API_SECRET`
     ```
     xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
     ```

---

## 📋 ขั้นตอนที่ 3: Setup Hugging Face Space (10 นาที)

### **3.1 สร้าง Space**

1. ไปที่ [huggingface.co/spaces](https://huggingface.co/spaces)
2. กด **Create new Space**
3. ตั้งค่า:
   - **Name**: `hematology-ai` (หรือชื่อที่ต้องการ)
   - **SDK**: เลือก **Streamlit**
   - **Visibility**: **Public** (ฟรี) หรือ **Private** (ต้อง upgrade)
   - **Hardware**: **CPU basic** (ฟรี) - พอสำหรับ inference
   - **License**: `MIT` (หรือตามต้องการ)
4. กด **Create Space**

---

### **3.2 Setup Environment Variables**

1. ใน Space → ไปที่ **Settings** (⚙️)
2. กด **Variables and secrets**
3. เพิ่ม Environment Variables ต่อไปนี้:

   **Supabase:**
   ```
   SUPABASE_URL=https://xxxxx.supabase.co
   SUPABASE_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
   SUPABASE_STORAGE_BUCKET=images
   ```

   **Cloudinary:**
   ```
   CLOUDINARY_CLOUD_NAME=xxxxx
   CLOUDINARY_API_KEY=123456789012345
   CLOUDINARY_API_SECRET=xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
   ```

4. **Save** → Space จะ restart อัตโนมัติ

---

### **3.3 Upload Code**

#### **Option A: ผ่าน GitHub (แนะนำ)**

1. **Initialize Git** (ถ้ายังไม่มี):
   ```bash
   cd hematology_classifier
   git init
   git add .
   git commit -m "Hematology AI - Initial commit"
   ```

2. **Push to GitHub:**
   - สร้าง repository ใหม่บน GitHub
   - Push code:
     ```bash
     git remote add origin https://github.com/yourusername/hematology-ai.git
     git push -u origin main
     ```

3. **Connect to Hugging Face:**
   - ใน Space → **Settings** → **Repository**
   - เลือก GitHub repository
   - Space จะ auto-deploy

#### **Option B: Upload ผ่าน Web UI**

1. ใน Space → ไปที่ **Files and versions**
2. กด **Add file** → **Upload files**
3. Upload files ทีละไฟล์หรือ folder:
   - `app.py`
   - `streamlit_app.py`
   - `requirements_spaces.txt`
   - `README.md`
   - `supabase_config.py`
   - `cloudinary_config.py`
   - `configs/` (folder)
   - `src/` (folder)

---

## 📋 ขั้นตอนที่ 4: ตรวจสอบ Deployment (5 นาที)

### **4.1 ดู Logs**

1. ใน Space → ไปที่ **Logs**
2. ตรวจสอบว่าไม่มี errors
3. ควรเห็น:
   ```
   ✅ MONAI AI model loaded successfully!
   💾 Using Cloudinary for storage (25GB free - cloud)
   ```

---

### **4.2 ทดสอบ App**

1. เปิด Space URL (เช่น `https://huggingface.co/spaces/yourusername/hematology-ai`)
2. ไปที่หน้า **Upload & Analyze**
3. **ทดสอบ upload รูปภาพ**
4. ตรวจสอบว่า:
   - ✅ Upload สำเร็จ
   - ✅ Supabase บันทึกข้อมูล
   - ✅ Cloudinary เก็บรูปภาพ

---

### **4.3 ตรวจสอบ Supabase**

1. ไปที่ Supabase → **Table Editor**
2. ตรวจสอบตาราง:
   - `images` - ควรมีข้อมูลรูปภาพ
   - `training_data` - ควรมีข้อมูล training
   - `predictions` - ควรมีผลการวิเคราะห์

---

### **4.4 ตรวจสอบ Cloudinary**

1. ไปที่ Cloudinary → **Media Library**
2. ตรวจสอบว่า:
   - ✅ มี folder `hematology/`
   - ✅ มีรูปภาพที่ upload

---

## ✅ Checklist

### **Supabase:**
- [ ] ✅ Project สร้างแล้ว
- [ ] ✅ Database schema รันแล้ว
- [ ] ✅ Storage bucket `images` สร้างแล้ว
- [ ] ✅ API keys copy แล้ว

### **Cloudinary:**
- [ ] ✅ Account สร้างแล้ว
- [ ] ✅ API keys copy แล้ว

### **Hugging Face:**
- [ ] ✅ Space สร้างแล้ว
- [ ] ✅ Environment variables setup แล้ว
- [ ] ✅ Code upload แล้ว
- [ ] ✅ Deployment สำเร็จ

### **Testing:**
- [ ] ✅ App เปิดได้
- [ ] ✅ Upload รูปภาพได้
- [ ] ✅ Supabase เก็บข้อมูลได้
- [ ] ✅ Cloudinary เก็บรูปภาพได้

---

## 🎯 สรุปลำดับการทำ

### **วันนี้ทำ:**
1. ✅ Setup Supabase (Database + Storage)
2. ✅ Get API keys (Supabase + Cloudinary)
3. ✅ สร้าง Hugging Face Space
4. ✅ Setup Environment Variables
5. ✅ Upload Code

### **พรุ่งนี้ทำ:**
1. ✅ ทดสอบ upload รูปภาพ
2. ✅ ตรวจสอบว่าทุกอย่างทำงาน
3. ✅ ปรับแต่ง (ถ้าต้องการ)

---

## 📝 Tips

1. **เก็บ API Keys ไว้ปลอดภัย:**
   - อย่า commit `.env` file ไป GitHub
   - ใช้ Environment Variables ใน Hugging Face

2. **ทดสอบทีละขั้นตอน:**
   - Setup Supabase → ทดสอบ
   - Setup Cloudinary → ทดสอบ
   - Setup Hugging Face → ทดสอบ

3. **Monitor Logs:**
   - ดู Logs ใน Hugging Face Space เสมอ
   - ดู Logs ใน Supabase Dashboard

4. **Backup:**
   - Backup API keys ไว้
   - Export database ถ้าต้องการ

---

## 🆘 Troubleshooting

### **Problem: Space ไม่ deploy**
- ตรวจสอบ `requirements_spaces.txt` มี dependencies ครบ
- ดู Logs ใน Space

### **Problem: Supabase connection failed**
- ตรวจสอบ Environment Variables ถูกต้อง
- ตรวจสอบ API keys

### **Problem: Cloudinary upload failed**
- ตรวจสอบ API keys ถูกต้อง
- ตรวจสอบ Cloudinary account active

---

## 📚 เอกสารเพิ่มเติม

- `DEPLOY_INSTRUCTIONS.md` - คู่มือ deploy แบบละเอียด
- `QUICK_START.md` - Quick start guide
- `FREE_STORAGE_OPTIONS.md` - ข้อมูล storage options

---

**เริ่มทำตามขั้นตอนที่ 1 เลยค่ะ! 🚀**

