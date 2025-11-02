# 🔑 API Keys Template

## 📝 Copy API Keys ลงที่นี่ (เพื่อความสะดวก)

### **Supabase Keys:**

```
SUPABASE_URL=https://
SUPABASE_KEY=
SUPABASE_STORAGE_BUCKET=images
SUPABASE_SERVICE_KEY=  (ถ้าต้องการ)
```

**วิธีหา:**
- ไปที่ Supabase → Settings → API
- Copy Project URL และ anon key

---

### **Cloudinary Keys:**

```
CLOUDINARY_CLOUD_NAME=
CLOUDINARY_API_KEY=
CLOUDINARY_API_SECRET=
```

**วิธีหา:**
- ไปที่ Cloudinary Dashboard
- Copy Cloud name, API Key, API Secret

---

## ⚠️ ข้อควรระวัง

1. **อย่า commit ไฟล์นี้ไป GitHub!**
   - เก็บไว้ที่ local เท่านั้น
   - ใช้ `.env` file สำหรับจริง

2. **ใช้ Environment Variables ใน Hugging Face:**
   - ไปที่ Space → Settings → Variables and secrets
   - เพิ่ม keys ที่นั่น (ไม่ต้องใช้ `.env` file)

3. **เก็บ API Secret ไว้ปลอดภัย:**
   - อย่าแชร์ให้คนอื่น
   - ถ้า leak → generate ใหม่

---

## 📋 ตัวอย่าง Format

### **สำหรับ Hugging Face Spaces:**
```
SUPABASE_URL=https://xxxxx.supabase.co
SUPABASE_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6Inh4eHh4eHh4eHh4eHh4eHh4eHgiLCJyb2xlIjoiYW5vbiIsImlhdCI6MTY...
SUPABASE_STORAGE_BUCKET=images
CLOUDINARY_CLOUD_NAME=xxxxx
CLOUDINARY_API_KEY=123456789012345
CLOUDINARY_API_SECRET=xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

---

**Copy API keys ลงที่นี่เพื่อความสะดวก แต่อย่า commit ไฟล์นี้ไป GitHub!**

