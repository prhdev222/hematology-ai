# 🔗 วิธี Connect GitHub ไป Hugging Face Space

## 📋 ขั้นตอนการ Connect GitHub

### **ขั้นตอนที่ 1: สร้าง GitHub Repository (ถ้ายังไม่มี)**

#### **1.1 สร้าง Repository บน GitHub**

1. ไปที่ [github.com](https://github.com)
2. กด **+** (มุมขวาบน) → **New repository**
3. ตั้งค่า:
   - **Repository name**: `hematology-ai` (หรือชื่อที่ต้องการ)
   - **Description**: `Hematology AI - Blood Smear Analysis using MONAI`
   - **Visibility**: **Public** (ฟรี) หรือ **Private** (ต้อง upgrade)
   - **อย่า** ✅ initialize with README (เรามีอยู่แล้ว)
   - **อย่า** ✅ add .gitignore (เพิ่มเองได้)
   - **อย่า** ✅ choose a license (เพิ่มเองได้)
4. กด **Create repository**

#### **1.2 GitHub จะแสดงคำสั่ง Git**

GitHub จะแสดงคำสั่ง Git ให้ copy ไว้ (จะใช้ทีหลัง)

---

### **ขั้นตอนที่ 2: Push Code ไป GitHub**

#### **2.1 Initialize Git (ถ้ายังไม่มี)**

เปิด terminal/command prompt ในโฟลเดอร์ `hematology_classifier`:

```bash
cd C:\Users\urare\OneDrive\Documents\Monai2\hematology_classifier
git init
```

#### **2.2 Add และ Commit Files**

```bash
git add .
git commit -m "Hematology AI - Initial commit for Hugging Face Spaces"
```

#### **2.3 Connect ไป GitHub Repository**

**ใช้คำสั่งที่ GitHub แสดงให้** (จากขั้นตอนที่ 1.2):

```bash
git remote add origin https://github.com/yourusername/hematology-ai.git
git branch -M main
git push -u origin main
```

**หมายเหตุ:** แทนที่ `yourusername` ด้วย GitHub username ของคุณ

**ตัวอย่าง:**
```bash
git remote add origin https://github.com/username/hematology-ai.git
git branch -M main
git push -u origin main
```

#### **2.4 ถ้า GitHub ต้องการ Authentication**

1. **ถ้าใช้ HTTPS:**
   - GitHub จะถาม username และ password
   - **ไม่ใช่ password ปกติ** แต่ใช้ **Personal Access Token**
   - ต้องสร้าง Personal Access Token ก่อน

2. **วิธีสร้าง Personal Access Token:**
   - ไปที่ GitHub → **Settings** → **Developer settings** → **Personal access tokens** → **Tokens (classic)**
   - กด **Generate new token (classic)**
   - ตั้งชื่อ: `huggingface-spaces`
   - เลือก scopes: ✅ `repo` (full control)
   - กด **Generate token**
   - **Copy token ไว้** (จะแสดงแค่ครั้งเดียว!)

3. **ใช้ Token แทน Password:**
   ```bash
   Username: your_username
   Password: <paste Personal Access Token>
   ```

---

### **ขั้นตอนที่ 3: Connect GitHub ไป Hugging Face Space**

#### **3.1 ไปที่ Hugging Face Space**

1. ไปที่ Space ที่สร้างแล้ว (เช่น `https://huggingface.co/spaces/yourusername/hematology-ai`)
2. ไปที่ **Settings** (⚙️) - เมนูซ้ายล่าง

#### **3.2 Connect Repository**

1. ใน **Settings** → **Repository** (เมนูซ้าย)
2. กด **Connect existing repository**
3. เลือก:
   - **Git provider**: **GitHub**
   - **Repository**: เลือก `yourusername/hematology-ai`
4. กด **Connect**

#### **3.3 Authorization (ถ้ายังไม่เคย)**

1. Hugging Face จะขอ permission ไป GitHub
2. กด **Authorize huggingface**
3. GitHub จะถาม permission → กด **Authorize**
4. ✅ Connection สำเร็จ

---

### **ขั้นตอนที่ 4: ตรวจสอบ Connection**

#### **4.1 ดูใน Settings**

1. ไปที่ Space → **Settings** → **Repository**
2. ควรเห็น:
   - ✅ **Connected to**: `github.com/yourusername/hematology-ai`
   - ✅ **Default branch**: `main`

#### **4.2 ดูใน Files**

1. ไปที่ Space → **Files and versions**
2. ควรเห็น files ทั้งหมดจาก GitHub
3. ✅ Files sync แล้ว

---

## ✅ Checklist

### **GitHub:**
- [ ] ✅ Repository สร้างแล้ว
- [ ] ✅ Code push ไป GitHub แล้ว
- [ ] ✅ Personal Access Token สร้างแล้ว (ถ้าต้องการ)

### **Hugging Face:**
- [ ] ✅ Space สร้างแล้ว
- [ ] ✅ Connect GitHub repository แล้ว
- [ ] ✅ Files sync แล้ว

---

## 🔧 Troubleshooting

### **Problem: git push failed - authentication**

**วิธีแก้:**
1. ใช้ **Personal Access Token** แทน password
2. หรือใช้ **SSH** แทน HTTPS

**วิธีเปลี่ยนเป็น SSH:**
```bash
git remote set-url origin git@github.com:yourusername/hematology-ai.git
```

**Setup SSH key:**
- ไปที่ GitHub → **Settings** → **SSH and GPG keys**
- เพิ่ม SSH key ใหม่

---

### **Problem: Repository not found in Hugging Face**

**วิธีแก้:**
1. ตรวจสอบว่า repository เป็น **Public** (หรือ Hugging Face มี access)
2. ตรวจสอบว่า authorize สำเร็จ
3. Refresh หน้า Hugging Face

---

### **Problem: Files not syncing**

**วิธีแก้:**
1. Push code ใหม่ไป GitHub
2. ใน Hugging Face → **Files and versions** → **Refresh**
3. หรือกด **Redeploy** ใน Space

---

## 💡 Tips

1. **ใช้ Public Repository (แนะนำ):**
   - ง่ายต่อการ sync
   - ไม่ต้อง worry เรื่อง permissions

2. **Auto-deploy:**
   - เมื่อ push code ไป GitHub → Space จะ auto-deploy
   - ไม่ต้อง upload manual

3. **Branch Management:**
   - ใช้ `main` branch เป็น default
   - Push code ไป `main` → Space auto-update

---

## 📝 สรุปขั้นตอน

### **สรุป 4 ขั้นตอน:**

1. ✅ **สร้าง GitHub repository**
2. ✅ **Push code ไป GitHub**
3. ✅ **Connect GitHub ไป Hugging Face Space**
4. ✅ **ตรวจสอบ Connection**

---

## 🚀 หลังจาก Connect สำเร็จ

1. ✅ **Auto-deploy:** เมื่อ push code → Space จะ auto-update
2. ✅ **Version Control:** ดู commit history
3. ✅ **Easy Updates:** แค่ push code ใหม่

---

**ลองทำตามขั้นตอนที่ 1-3 เลยค่ะ! 🚀**

