# 📤 วิธี Upload Code ไป Hugging Face Spaces (Docker SDK)

## ✅ สิ่งที่เตรียมไว้แล้ว

คุณเลือก **Docker SDK** แล้ว! ฉันได้แก้ไขไฟล์ให้พร้อมแล้ว:

- ✅ `Dockerfile` - พร้อมใช้งาน
- ✅ `README.md` - ตั้งค่า `sdk: docker` แล้ว
- ✅ `app.py` - Entry point สำหรับ Streamlit
- ✅ `requirements_spaces.txt` - Dependencies

---

## 📋 ขั้นตอน Upload Code

### **Option A: ผ่าน GitHub (แนะนำ - ง่ายที่สุด)**

#### **1. Initialize Git (ถ้ายังไม่มี)**

```bash
cd hematology_classifier
git init
git add .
git commit -m "Hematology AI - Initial commit for Hugging Face Spaces"
```

#### **2. สร้าง GitHub Repository**

1. ไปที่ [github.com](https://github.com)
2. กด **New repository**
3. ตั้งชื่อ: `hematology-ai` (หรือชื่อที่ต้องการ)
4. **Public** (ฟรี) หรือ **Private** (ต้อง upgrade)
5. **ไม่ต้อง** initialize with README (มีอยู่แล้ว)
6. กด **Create repository**

#### **3. Push Code ไป GitHub**

```bash
git remote add origin https://github.com/yourusername/hematology-ai.git
git branch -M main
git push -u origin main
```

#### **4. Connect ไป Hugging Face Space**

1. ใน Hugging Face Space → **Settings** (⚙️)
2. ไปที่ **Repository**
3. เลือก **Connect existing repository**
4. เลือก GitHub repository ที่สร้าง
5. ✅ Space จะ auto-deploy

---

### **Option B: Upload ผ่าน Web UI (ถ้าไม่ใช้ Git)**

#### **1. ไปที่ Space Files**

1. ใน Space → ไปที่ **Files and versions**
2. กด **Add file** → **Upload files**

#### **2. Upload ไฟล์สำคัญ (ตามลำดับ)**

**ไฟล์หลัก (สำคัญมาก!):**
1. `Dockerfile` ⭐ (สำคัญที่สุด!)
2. `app.py`
3. `streamlit_app.py`
4. `requirements_spaces.txt`
5. `README.md`

**ไฟล์ Config:**
6. `supabase_config.py`
7. `cloudinary_config.py`
8. `.env.example` (ถ้ามี)

**Folders:**
9. `configs/` (folder) - Upload ทั้ง folder
10. `src/` (folder) - Upload ทั้ง folder

---

## 🔑 Setup Environment Variables

**สำคัญมาก!** ต้อง setup ก่อน Space จะทำงาน

1. ใน Space → **Settings** → **Variables and secrets**
2. กด **Add a new variable**
3. เพิ่มทีละตัว:

```
SUPABASE_URL=https://xxx.supabase.co
SUPABASE_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
SUPABASE_STORAGE_BUCKET=images
CLOUDINARY_CLOUD_NAME=xxx
CLOUDINARY_API_KEY=xxx
CLOUDINARY_API_SECRET=xxx
```

4. **Save** → Space จะ rebuild อัตโนมัติ

---

## 📁 ไฟล์ที่ต้อง Upload (Checklist)

### **ไฟล์หลัก:**
- [ ] `Dockerfile` ⭐ (สำคัญ!)
- [ ] `app.py`
- [ ] `streamlit_app.py`
- [ ] `requirements_spaces.txt`
- [ ] `README.md`

### **ไฟล์ Config:**
- [ ] `supabase_config.py`
- [ ] `cloudinary_config.py`
- [ ] `.env.example` (optional)

### **Folders:**
- [ ] `configs/` (folder + files inside)
- [ ] `src/` (folder + files inside)

---

## ⏱️ Timeline

### **ถ้าใช้ GitHub:**
1. Push code → 2 นาที
2. Connect GitHub → 1 นาที
3. Auto-deploy → 5-10 นาที
4. **Total: ≈ 15 นาที**

### **ถ้าใช้ Web UI:**
1. Upload files → 5-10 นาที
2. Setup environment variables → 2 นาที
3. Build → 5-10 นาที
4. **Total: ≈ 20 นาที**

---

## ✅ Checklist

- [ ] ✅ `Dockerfile` upload แล้ว
- [ ] ✅ ไฟล์หลัก upload แล้ว
- [ ] ✅ Folders upload แล้ว (`configs/`, `src/`)
- [ ] ✅ Environment variables setup แล้ว
- [ ] ✅ Space กำลัง build (ดู Logs)
- [ ] ✅ Build สำเร็จ (ดู Logs)
- [ ] ✅ App เปิดได้

---

## 🔍 ตรวจสอบ Deployment

### **1. ดู Logs**

1. ใน Space → ไปที่ **Logs**
2. ตรวจสอบว่า:
   - ✅ Docker build เริ่มต้น
   - ✅ ไม่มี errors
   - ✅ Streamlit เริ่มทำงาน

### **2. ทดสอบ App**

1. เปิด Space URL
2. ตรวจสอบว่า:
   - ✅ App เปิดได้
   - ✅ เห็น "✅ MONAI AI model loaded successfully!"
   - ✅ เห็น "💾 Using Cloudinary for storage"

---

## 🆘 Troubleshooting

### **Problem: Docker build failed**
- ตรวจสอบ `Dockerfile` syntax
- ตรวจสอบ `requirements_spaces.txt`
- ดู Logs → ดู error message

### **Problem: ModuleNotFoundError**
- ตรวจสอบ `requirements_spaces.txt` มี dependencies ครบ
- ดู Logs → ดูว่า module ไหนขาด

### **Problem: Streamlit ไม่ทำงาน**
- ตรวจสอบ `app.py` ถูกต้อง
- ตรวจสอบ environment variables
- ดู Logs → ดู error message

---

## 💡 Tips

1. **ใช้ GitHub (แนะนำ):**
   - ง่ายต่อการ update code
   - Auto-deploy เมื่อ push

2. **Monitor Logs:**
   - ดู Logs เสมอเมื่อมีปัญหา
   - Error messages ชัดเจน

3. **Test Locally ก่อน:**
   - ทดสอบ `Dockerfile` ใน local ก่อน upload
   - แก้ไข errors ก่อน deploy

---

## 📝 ขั้นตอนต่อไป

หลังจาก upload code แล้ว:

1. ✅ Setup Environment Variables
2. ✅ ตรวจสอบ Logs
3. ✅ ทดสอบ App
4. ✅ ทดสอบ upload รูปภาพ

---

**พร้อม upload code แล้วค่ะ! 🚀**

**แนะนำ:** ใช้ GitHub จะง่ายกว่าค่ะ (Option A)

