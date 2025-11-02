# 🚀 Quick Start Guide: Deploy to Hugging Face Spaces + Supabase

## ✅ สิ่งที่เตรียมไว้แล้ว

ฉันได้เตรียมไฟล์ทั้งหมดสำหรับ deployment แล้ว:

### 1. **ไฟล์หลัก:**
- ✅ `app.py` - Entry point สำหรับ Hugging Face Spaces
- ✅ `requirements_spaces.txt` - Dependencies สำหรับ Spaces
- ✅ `README.md` - Space description
- ✅ `supabase_config.py` - Supabase integration functions
- ✅ `supabase_setup.sql` - Database schema

### 2. **การแก้ไข:**
- ✅ `streamlit_app.py` - เพิ่ม Supabase support แล้ว
- ✅ Auto-detect Supabase หรือ Local storage
- ✅ ทำงานได้ทั้งแบบ Local และ Cloud

---

## 📋 ขั้นตอนการ Deploy (แบบย่อ)

### **ขั้นที่ 1: Setup Supabase (5 นาที)**

1. ไปที่ [supabase.com](https://supabase.com) → Sign up
2. สร้าง Project ใหม่ → รอให้พร้อม (2-3 นาที)
3. ไปที่ **SQL Editor** → Copy เนื้อหาจาก `supabase_setup.sql` → Run
4. ไปที่ **Storage** → สร้าง bucket ชื่อ `images` → ตั้งเป็น **Public**
5. ไปที่ **Settings** → **API** → Copy:
   - **Project URL** → `SUPABASE_URL`
   - **anon public** key → `SUPABASE_KEY`

---

### **ขั้นที่ 2: Setup Hugging Face Space (5 นาที)**

1. ไปที่ [huggingface.co](https://huggingface.co) → Sign up
2. ไปที่ [huggingface.co/spaces](https://huggingface.co/spaces) → **Create new Space**
3. ตั้งค่า:
   - **Name**: `hematology-ai` (หรือชื่อที่ต้องการ)
   - **SDK**: `Streamlit`
   - **Visibility**: `Public`
   - **Hardware**: `CPU basic`
4. กด **Create Space**

---

### **ขั้นที่ 3: Upload Code (10 นาที)**

#### **Option A: ผ่าน GitHub (แนะนำ)**

1. Push code ไป GitHub:
   ```bash
   git init
   git add .
   git commit -m "Hematology AI app"
   git remote add origin https://github.com/yourusername/repo.git
   git push -u origin main
   ```

2. ใน Hugging Face Space:
   - ไปที่ **Settings** → **Repository**
   - เลือก GitHub repository
   - Space จะ auto-deploy

#### **Option B: Upload ผ่าน Web UI**

1. ไปที่ Space → **Files and versions** → **Upload file**
2. Upload files:
   - `app.py`
   - `streamlit_app.py`
   - `requirements_spaces.txt`
   - `README.md`
   - `supabase_config.py`
   - และ folders: `configs/`, `src/`

---

### **ขั้นที่ 4: Setup Environment Variables (2 นาที)**

1. ไปที่ Space → **Settings** → **Variables and secrets**
2. เพิ่ม:
   ```
   SUPABASE_URL=https://xxx.supabase.co
   SUPABASE_KEY=your_key_here
   SUPABASE_STORAGE_BUCKET=images
   ```
3. **Save** → Space จะ restart

---

### **ขั้นที่ 5: ทดสอบ (2 นาที)**

1. เปิด Space URL
2. ทดสอบ upload รูปภาพ
3. ตรวจสอบว่า Supabase ทำงาน

---

## 🎯 Checklist

- [ ] ✅ Supabase project สร้างแล้ว
- [ ] ✅ Database schema รันแล้ว
- [ ] ✅ Storage bucket `images` สร้างแล้ว
- [ ] ✅ Hugging Face Space สร้างแล้ว
- [ ] ✅ Code upload แล้ว
- [ ] ✅ Environment variables setup แล้ว
- [ ] ✅ ทดสอบ upload รูปภาพสำเร็จ

---

## 📚 เอกสารเพิ่มเติม

- `DEPLOY_INSTRUCTIONS.md` - คู่มือ deploy แบบละเอียด
- `STREAMLIT_WITH_SUPABASE.md` - รายละเอียดการ integration
- `DEPLOYMENT_GUIDE.md` - คู่มือ deployment ครบถ้วน

---

## 💡 Tips

1. **ทดสอบ Local ก่อน**: ทดสอบ Supabase integration ใน local ก่อน deploy
2. **Monitor Logs**: ดู Logs ใน Space เมื่อมีปัญหา
3. **Environment Variables**: ตรวจสอบว่าตั้งค่าแล้ว

---

## 🆘 ถ้ามีปัญหา

1. **ดู Logs** ใน Hugging Face Space
2. **ตรวจสอบ Environment Variables**
3. **ตรวจสอบ Supabase Connection**
4. อ่าน `DEPLOY_INSTRUCTIONS.md` สำหรับ troubleshooting

---

**พร้อม deploy แล้ว! 🚀**

