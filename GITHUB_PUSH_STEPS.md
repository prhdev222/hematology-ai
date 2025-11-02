# 📤 วิธี Push Code ไป GitHub (Step-by-Step)

## 📋 ขั้นตอนที่ 1: สร้าง GitHub Repository

### **1.1 ไปที่ GitHub**

1. ไปที่ [github.com](https://github.com)
2. Login เข้า account

### **1.2 สร้าง New Repository**

1. กด **+** (มุมขวาบน) → **New repository**
2. ตั้งค่า:
   - **Repository name**: `hematology-ai`
   - **Description**: `Hematology AI - Blood Smear Analysis`
   - **Visibility**: ✅ **Public** (ฟรี) หรือ Private
   - ❌ **ไม่ต้อง** tick "Add a README file"
   - ❌ **ไม่ต้อง** tick "Add .gitignore"
   - ❌ **ไม่ต้อง** tick "Choose a license"
3. กด **Create repository**

### **1.3 GitHub จะแสดงคำสั่ง Git**

GitHub จะแสดงคำสั่ง Git 3 บรรทัด ให้ **copy ไว้** (จะใช้ทีหลัง)

---

## 📋 ขั้นตอนที่ 2: Push Code ไป GitHub

### **2.1 เปิด Terminal/Command Prompt**

1. ไปที่โฟลเดอร์ `hematology_classifier`:
   ```bash
   cd C:\Users\urare\OneDrive\Documents\Monai2\hematology_classifier
   ```

### **2.2 Initialize Git (ถ้ายังไม่มี)**

```bash
git init
```

### **2.3 Add Files**

```bash
git add .
```

### **2.4 Commit Files**

```bash
git commit -m "Hematology AI - Initial commit"
```

### **2.5 Connect ไป GitHub**

**ใช้คำสั่งที่ GitHub แสดงให้** (จากขั้นตอนที่ 1.3):

```bash
git remote add origin https://github.com/YOUR_USERNAME/hematology-ai.git
git branch -M main
git push -u origin main
```

**หมายเหตุ:** แทนที่ `YOUR_USERNAME` ด้วย GitHub username ของคุณ

**ตัวอย่าง:**
```bash
git remote add origin https://github.com/john/hematology-ai.git
git branch -M main
git push -u origin main
```

---

## 🔐 Authentication (ถ้าต้องการ)

### **ถ้า GitHub ถาม Username/Password:**

**ไม่ใช่ password ปกติ!** ต้องใช้ **Personal Access Token**

### **สร้าง Personal Access Token:**

1. ไปที่ GitHub → **Settings** (⚙️)
2. ไปที่ **Developer settings** (ล่างสุด)
3. กด **Personal access tokens** → **Tokens (classic)**
4. กด **Generate new token (classic)**
5. ตั้งค่า:
   - **Note**: `huggingface-spaces`
   - **Expiration**: เลือกระยะเวลา (เช่น 90 days)
   - **Select scopes**: ✅ `repo` (full control)
6. กด **Generate token**
7. **Copy token ไว้** (จะแสดงแค่ครั้งเดียว!)

### **ใช้ Token:**

```bash
Username: your_github_username
Password: <paste Personal Access Token ที่ copy ไว้>
```

---

## 📋 ขั้นตอนที่ 3: Connect ไป Hugging Face Space

### **3.1 ไปที่ Hugging Face Space**

1. ไปที่ Space ที่สร้างแล้ว
2. ไปที่ **Settings** (⚙️) - เมนูซ้ายล่าง

### **3.2 Connect Repository**

1. ใน **Settings** → ไปที่ **Repository** (เมนูซ้าย)
2. หาส่วน **Repository**
3. กด **Connect existing repository**
4. เลือก:
   - **Git provider**: **GitHub**
   - **Repository**: เลือก `yourusername/hematology-ai`
5. กด **Connect**

### **3.3 Authorization (ถ้ายังไม่เคย)**

1. Hugging Face จะแสดงหน้า authorization
2. กด **Authorize huggingface**
3. GitHub จะถาม permission → กด **Authorize huggingface**
4. ✅ Connection สำเร็จ!

---

## ✅ ตรวจสอบ Connection

### **1. ดูใน Settings**

1. Space → **Settings** → **Repository**
2. ควรเห็น:
   - ✅ **Connected to**: `github.com/yourusername/hematology-ai`
   - ✅ **Default branch**: `main`

### **2. ดูใน Files**

1. Space → **Files and versions**
2. ควรเห็น files ทั้งหมดจาก GitHub
3. ✅ Files sync แล้ว!

---

## 🔄 Update Code (หลัง Connect สำเร็จ)

### **เมื่อแก้ไข Code:**

1. **แก้ไข code ใน local**
2. **Push ไป GitHub:**
   ```bash
   git add .
   git commit -m "Update code"
   git push
   ```
3. ✅ **Space จะ auto-deploy** อัตโนมัติ!

---

## 📝 ตัวอย่างคำสั่งทั้งหมด

### **ถ้า Repository ชื่อ `hematology-ai` และ username คือ `john`:**

```bash
# 1. Initialize Git
git init

# 2. Add files
git add .

# 3. Commit
git commit -m "Hematology AI - Initial commit"

# 4. Connect to GitHub
git remote add origin https://github.com/john/hematology-ai.git
git branch -M main
git push -u origin main
```

---

## ⚠️ หมายเหตุ

### **ถ้า Repository มีอยู่แล้ว (จาก GitHub):**

**ใช้คำสั่งนี้แทน:**
```bash
git remote add origin https://github.com/yourusername/hematology-ai.git
git branch -M main
git push -u origin main
```

**ถ้า remote มีอยู่แล้ว (error: remote origin already exists):**
```bash
git remote set-url origin https://github.com/yourusername/hematology-ai.git
git push -u origin main
```

---

## 🆘 Troubleshooting

### **Problem: git push failed**

**วิธีแก้:**
1. ตรวจสอบว่า repository สร้างแล้ว
2. ตรวจสอบ URL ถูกต้อง
3. ใช้ Personal Access Token (ไม่ใช่ password)

### **Problem: Permission denied**

**วิธีแก้:**
1. ตรวจสอบว่า repository เป็น **Public** (หรือคุณมี access)
2. ใช้ Personal Access Token
3. หรือ setup SSH key

---

## ✅ Checklist

- [ ] ✅ GitHub repository สร้างแล้ว
- [ ] ✅ Git initialized แล้ว
- [ ] ✅ Files committed แล้ว
- [ ] ✅ Pushed ไป GitHub แล้ว
- [ ] ✅ Connect ไป Hugging Face Space แล้ว
- [ ] ✅ Files sync แล้ว

---

**ลองทำตามขั้นตอนนี้เลยค่ะ! 🚀**

