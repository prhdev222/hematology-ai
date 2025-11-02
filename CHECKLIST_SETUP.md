# ✅ Setup Checklist

## 📋 Checklist การ Setup

### **Step 1: Supabase Setup**
- [ ] สร้าง Supabase project แล้ว
- [ ] รัน SQL script (`supabase_setup.sql`) แล้ว
- [ ] สร้าง storage bucket `images` แล้ว
- [ ] Copy `SUPABASE_URL` แล้ว
- [ ] Copy `SUPABASE_KEY` แล้ว

---

### **Step 2: Cloudinary Setup**
- [ ] สร้าง Cloudinary account แล้ว
- [ ] Copy `CLOUDINARY_CLOUD_NAME` แล้ว
- [ ] Copy `CLOUDINARY_API_KEY` แล้ว
- [ ] Copy `CLOUDINARY_API_SECRET` แล้ว

---

### **Step 3: Hugging Face Setup**
- [ ] สร้าง Space แล้ว
- [ ] ตั้งค่า Environment Variables แล้ว:
  - [ ] `SUPABASE_URL`
  - [ ] `SUPABASE_KEY`
  - [ ] `SUPABASE_STORAGE_BUCKET`
  - [ ] `CLOUDINARY_CLOUD_NAME`
  - [ ] `CLOUDINARY_API_KEY`
  - [ ] `CLOUDINARY_API_SECRET`
- [ ] Upload code แล้ว
- [ ] Space deploy สำเร็จแล้ว

---

### **Step 4: Testing**
- [ ] App เปิดได้ (Space URL)
- [ ] เห็น "✅ MONAI AI model loaded successfully!"
- [ ] เห็น "💾 Using Cloudinary for storage"
- [ ] Upload รูปภาพได้
- [ ] ตรวจสอบ Supabase → Table Editor → `images` มีข้อมูล
- [ ] ตรวจสอบ Cloudinary → Media Library → มีรูปภาพ

---

## 🎯 ถ้า Checklist ครบแล้ว

✅ **พร้อมใช้งาน!**

ลอง:
1. Upload รูปภาพ
2. Label รูปภาพ
3. Export Dataset

---

## 📝 ถ้ายังไม่ครบ

ทำตาม `SETUP_STEP_BY_STEP.md` ทีละขั้นตอน

