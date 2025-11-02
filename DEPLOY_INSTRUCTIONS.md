# 🚀 คู่มือ Deploy ไป Hugging Face Spaces + Supabase

## 📋 ขั้นตอนการ Deploy

### **ขั้นที่ 1: Setup Supabase**

1. **สร้าง Supabase Account:**
   - ไปที่ [supabase.com](https://supabase.com)
   - Sign up / Login
   - สร้าง Project ใหม่

2. **Setup Database:**
   - ไปที่ **SQL Editor**
   - Copy เนื้อหาจาก `supabase_setup.sql`
   - Run SQL script
   - ✅ Database จะถูกสร้างอัตโนมัติ

3. **Setup Storage:**
   - ไปที่ **Storage**
   - สร้าง bucket ใหม่ชื่อ `images`
   - ตั้งค่าเป็น **Public** (ถ้าต้องการ public access)
   - ✅ Storage bucket พร้อมใช้งาน

4. **Get API Keys:**
   - ไปที่ **Settings** → **API**
   - Copy:
     - **Project URL** → `SUPABASE_URL`
     - **anon public** key → `SUPABASE_KEY`

---

### **ขั้นที่ 2: Setup Hugging Face Spaces**

1. **สร้าง Hugging Face Account:**
   - ไปที่ [huggingface.co](https://huggingface.co)
   - Sign up / Login

2. **สร้าง Space:**
   - ไปที่ [huggingface.co/spaces](https://huggingface.co/spaces)
   - กด **Create new Space**
   - ตั้งค่า:
     - **Name**: `hematology-ai` (หรือชื่อที่ต้องการ)
     - **SDK**: `Streamlit`
     - **Visibility**: `Public` (ฟรี) หรือ `Private` (ต้อง upgrade)
     - **Hardware**: `CPU basic` (ฟรี)
   - กด **Create Space**

3. **Connect GitHub (แนะนำ):**
   - กด **Connect GitHub** ใน Space
   - เลือก repository ที่มีโค้ด
   - หรือ **Push code directly** ผ่าน Git

---

### **ขั้นที่ 3: Setup Environment Variables**

1. **ใน Hugging Face Space:**
   - ไปที่ Space → **Settings** → **Variables and secrets**
   - เพิ่ม Environment Variables:
     ```
     SUPABASE_URL=https://your-project.supabase.co
     SUPABASE_KEY=your_anon_key_here
     SUPABASE_STORAGE_BUCKET=images
     ```

2. **Save และ Space จะ restart อัตโนมัติ**

---

### **ขั้นที่ 4: Deploy Code**

#### **Option A: ผ่าน Git (แนะนำ)**

1. **Initialize Git (ถ้ายังไม่มี):**
   ```bash
   cd hematology_classifier
   git init
   git add .
   git commit -m "Initial commit for Hugging Face Spaces"
   ```

2. **Push to GitHub:**
   ```bash
   git remote add origin https://github.com/yourusername/your-repo.git
   git push -u origin main
   ```

3. **Connect to Hugging Face Space:**
   - ไปที่ Space → **Settings** → **Repository**
   - เลือก GitHub repository
   - Space จะ auto-deploy

#### **Option B: Upload ผ่าน Web UI**

1. **Upload files:**
   - `app.py`
   - `streamlit_app.py`
   - `requirements_spaces.txt`
   - `README.md`
   - `supabase_config.py`
   - `configs/` (folder)
   - `src/` (folder)

2. **Space จะ auto-install dependencies และ deploy**

---

### **ขั้นที่ 5: ตรวจสอบการ Deploy**

1. **ดู Logs:**
   - ไปที่ Space → **Logs**
   - ตรวจสอบว่าไม่มี errors

2. **ทดสอบ App:**
   - เปิด Space URL
   - ทดสอบ upload รูปภาพ
   - ตรวจสอบว่า Supabase ทำงาน

---

## 📁 ไฟล์ที่ต้องมีใน Repository

```
hematology_classifier/
├── app.py                      # Hugging Face entry point
├── streamlit_app.py            # Main Streamlit app
├── requirements_spaces.txt     # Dependencies for Spaces
├── README.md                   # Space description
├── supabase_config.py          # Supabase integration
├── supabase_setup.sql          # Database schema
├── .env.example                # Environment variables template
├── configs/                    # Configuration files
│   ├── main_config.py
│   ├── class_mapping.py
│   ├── data_config.py
│   └── model_config.py
└── src/                        # Source code
    ├── models/
    ├── data/
    └── visualization/
```

---

## ✅ Checklist

- [ ] ✅ สร้าง Supabase project และ setup database
- [ ] ✅ สร้าง storage bucket `images`
- [ ] ✅ Copy API keys (URL + Key)
- [ ] ✅ สร้าง Hugging Face Space
- [ ] ✅ Setup environment variables ใน Space
- [ ] ✅ Upload/Push code ไป Space
- [ ] ✅ ตรวจสอบ deployment สำเร็จ
- [ ] ✅ ทดสอบ upload รูปภาพ
- [ ] ✅ ทดสอบ Supabase integration

---

## 🔧 Troubleshooting

### **Problem: Import errors**
- ตรวจสอบว่า `requirements_spaces.txt` มี dependencies ครบ
- ดู Logs ใน Space

### **Problem: Supabase connection failed**
- ตรวจสอบ environment variables
- ตรวจสอบ API keys ถูกต้อง

### **Problem: Storage upload failed**
- ตรวจสอบว่า bucket `images` ถูกสร้างแล้ว
- ตรวจสอบ bucket permissions (Public)

### **Problem: Database errors**
- ตรวจสอบว่า SQL script รันสำเร็จ
- ตรวจสอบ RLS policies

---

## 💡 Tips

1. **ใช้ Git (แนะนำ):**
   - ง่ายต่อการ update code
   - Auto-deploy เมื่อ push

2. **Monitor Logs:**
   - ตรวจสอบ Logs เสมอเมื่อมีปัญหา

3. **Test Locally ก่อน:**
   - ทดสอบ Supabase integration ใน local ก่อน deploy

4. **Environment Variables:**
   - อย่า commit `.env` file
   - ใช้ `.env.example` แทน

---

## 📚 Resources

- [Hugging Face Spaces Docs](https://huggingface.co/docs/hub/spaces)
- [Supabase Docs](https://supabase.com/docs)
- [Supabase Python Client](https://github.com/supabase/supabase-py)

---

**พร้อม deploy แล้ว! 🚀**

