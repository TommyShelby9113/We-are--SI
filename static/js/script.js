// script.js

// --- بخش 1: مدیریت آپلود و پیش‌نمایش عکس ---
const skinImageInput = document.getElementById('skinImageInput');
const fileInfo = document.getElementById('fileInfo');
const uploadArea = document.getElementById('uploadArea');
const previewImage = document.getElementById('previewImage');

// وقتی کاربر فایل را انتخاب کرد
skinImageInput.addEventListener('change', function(event) {
    const file = event.target.files[0];
    if (file) {
        fileInfo.textContent = `فایل انتخاب شده: ${file.name} (${(file.size / 1024).toFixed(2)} KB)`;
        
        // نمایش پیش‌نمایش
        const reader = new FileReader();
        reader.onload = function(e) {
            previewImage.src = e.target.result;
        };
        reader.readAsDataURL(file);
        
        uploadArea.style.borderColor = '#00a86b';
        uploadArea.style.backgroundColor = '#e0f7f0';
    }
});

// قابلیت کشیدن و رها کردن (drag & drop)
uploadArea.addEventListener('dragover', function(e) {
    e.preventDefault();
    uploadArea.style.borderColor = '#ffd700';
    uploadArea.style.backgroundColor = '#fff9e6';
});

uploadArea.addEventListener('dragleave', function() {
    uploadArea.style.borderColor = '#00a86b';
    uploadArea.style.backgroundColor = '#e0f7f0';
});

uploadArea.addEventListener('drop', function(e) {
    e.preventDefault();
    const file = e.dataTransfer.files[0];
    if (file && file.type.startsWith('image/')) {
        skinImageInput.files = e.dataTransfer.files;
        fileInfo.textContent = `فایل انتخاب شده: ${file.name} (${(file.size / 1024).toFixed(2)} KB)`;
        
        const reader = new FileReader();
        reader.onload = function(e) {
            previewImage.src = e.target.result;
        };
        reader.readAsDataURL(file);
        
        uploadArea.style.borderColor = '#00a86b';
        uploadArea.style.backgroundColor = '#e0f7f0';
    } else {
        alert('لطفاً فقط فایل تصویری انتخاب کنید.');
    }
});

// --- بخش 2: ارسال عکس برای پردازش به بک‌اند ---
async function processImage() {
    const fileInput = document.getElementById('skinImageInput');
    if (!fileInput.files[0]) {
        alert('لطفاً ابتدا یک تصویر انتخاب کنید.');
        return;
    }
    
    const processBtn = document.getElementById('processBtn');
    const loading = document.getElementById('loading');
    const resultCard = document.getElementById('resultCard');
    
    processBtn.style.display = 'none';
    loading.style.display = 'block';
    
    const formData = new FormData();
    formData.append('skin_image', fileInput.files[0]);
    
    try {
        const response = await fetch('/upload', {
            method: 'POST',
            body: formData
        });
        
        const result = await response.json();
        loading.style.display = 'none';
        processBtn.style.display = 'inline-flex';
        
        if (result.error) {
            alert(`خطا: ${result.error}`);
            return;
        }
        
        // نمایش نتیجه
        document.getElementById('resultClass').textContent = result.class_name;
        document.getElementById('resultMalignancy').textContent = result.is_malignant;
        document.getElementById('resultConfidence').textContent = `${result.confidence}%`;
        
        // نوار پیشرفت درصد اطمینان
        const confidenceBar = document.getElementById('confidenceBar');
        confidenceBar.style.width = `${result.confidence}%`;
        
        // رنگ‌بندی بر اساس درصد اطمینان
        if (result.confidence >= 80) {
            confidenceBar.style.background = 'linear-gradient(90deg, #00a86b 0%, #00cc88 100%)';
        } else if (result.confidence >= 60) {
            confidenceBar.style.background = 'linear-gradient(90deg, #ffd700 0%, #ffed4e 100%)';
        } else {
            confidenceBar.style.background = 'linear-gradient(90deg, #ff6b6b 0%, #ff8e8e 100%)';
        }
        
        resultCard.style.display = 'block';
        
        // اسکرول به نتیجه
        resultCard.scrollIntoView({ behavior: 'smooth' });
        
    } catch (error) {
        console.error('Error:', error);
        loading.style.display = 'none';
        processBtn.style.display = 'inline-flex';
        alert('خطا در ارتباط با سرور. لطفاً دوباره تلاش کنید.');
    }
}

// --- بخش 3: چت‌بات پزشکی ---
async function sendMessage() {
    const userInput = document.getElementById('userMessage');
    const message = userInput.value.trim();
    
    if (!message) {
        alert('لطفاً پیام خود را بنویسید.');
        return;
    }
    
    const chatMessages = document.getElementById('chatMessages');
    
    // نمایش پیام کاربر
    const userMessageDiv = document.createElement('div');
    userMessageDiv.className = 'message user-message';
    userMessageDiv.innerHTML = `
        <div class="message-sender"><i class="fas fa-user"></i> شما</div>
        <div class="message-content">${message}</div>
    `;
    chatMessages.appendChild(userMessageDiv);
    
    userInput.value = '';
    
    // نمایش وضعیت "در حال تایپ"
    const typingIndicator = document.createElement('div');
    typingIndicator.className = 'message bot-message';
    typingIndicator.innerHTML = `
        <div class="message-sender"><i class="fas fa-robot"></i> SI-Medical-AI</div>
        <div class="message-content" id="typingIndicator">
            <i class="fas fa-ellipsis-h"></i> در حال پاسخ‌گویی...
        </div>
    `;
    chatMessages.appendChild(typingIndicator);
    chatMessages.scrollTop = chatMessages.scrollHeight;
    
    try {
        const response = await fetch('/chat', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ message: message })
        });
        
        const data = await response.json();
        
        // حذف نشانگر "در حال تایپ"
        typingIndicator.remove();
        
        // نمایش پاسخ ربات
        const botMessageDiv = document.createElement('div');
        botMessageDiv.className = 'message bot-message';
        
        if (data.error) {
            botMessageDiv.innerHTML = `
                <div class="message-sender"><i class="fas fa-robot"></i> SI-Medical-AI</div>
                <div class="message-content">
                    <i class="fas fa-exclamation-triangle"></i>
                    خطا در دریافت پاسخ: ${data.error}
                </div>
            `;
        } else {
            botMessageDiv.innerHTML = `
                <div class="message-sender"><i class="fas fa-robot"></i> SI-Medical-AI</div>
                <div class="message-content">${data.reply}</div>
            `;
        }
        
        chatMessages.appendChild(botMessageDiv);
        chatMessages.scrollTop = chatMessages.scrollHeight;
        
    } catch (error) {
        console.error('Error:', error);
        typingIndicator.remove();
        
        const errorMessage = document.createElement('div');
        errorMessage.className = 'message bot-message';
        errorMessage.innerHTML = `
            <div class="message-sender"><i class="fas fa-robot"></i> SI-Medical-AI</div>
            <div class="message-content">
                <i class="fas fa-exclamation-triangle"></i>
                خطا در ارتباط با سرور. لطفاً دوباره تلاش کنید.
            </div>
        `;
        chatMessages.appendChild(errorMessage);
        chatMessages.scrollTop = chatMessages.scrollHeight;
    }
}

// ارسال پیام با کلید Enter
document.getElementById('userMessage').addEventListener('keypress', function(e) {
    if (e.key === 'Enter') {
        sendMessage();
    }
});

// --- بخش 4: محاسبه دوز دارو ---
async function calculateDose() {
    const weight = document.getElementById('weight').value;
    const age = document.getElementById('age').value;
    const geneticMarker = document.getElementById('geneticMarker').value;
    const drugName = document.getElementById('drugName').value;
    
    const doseResult = document.getElementById('doseResult');
    
    try {
        const response = await fetch('/calculate_dose', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                weight: weight,
                age: age,
                genetic_marker: geneticMarker,
                drug_name: drugName
            })
        });
        
        const data = await response.json();
        
        document.getElementById('resultDrug').textContent = data.drug;
        document.getElementById('resultDose').textContent = data.recommended_dose_mg;
        document.getElementById('resultMetabolism').textContent = 
            geneticMarker === 'slow_metabolizer' ? 'متابولیسم آهسته' : 
            geneticMarker === 'fast_metabolizer' ? 'متابولیسم سریع' : 'متابولیسم نرمال';
        document.getElementById('doseNotes').textContent = data.notes;
        
        doseResult.style.display = 'block';
        doseResult.scrollIntoView({ behavior: 'smooth' });
        
    } catch (error) {
        console.error('Error:', error);
        alert('خطا در محاسبه دوز. لطفاً دوباره تلاش کنید.');
    }
}

// --- بخش 5: ایجاد استیکرهای تزئینی ---
function createStickers() {
    const stickers = [
        { icon: 'fas fa-heartbeat', className: 'sticker sticker-1' },
        { icon: 'fas fa-stethoscope', className: 'sticker sticker-2' },
        { icon: 'fas fa-dna', className: 'sticker sticker-3' },
        { icon: 'fas fa-brain', className: 'sticker sticker-4' },
        { icon: 'fas fa-shield-alt', className: 'sticker sticker-5' }
    ];
    
    stickers.forEach(sticker => {
        const element = document.createElement('i');
        element.className = sticker.icon + ' ' + sticker.className;
        document.querySelector('main').appendChild(element);
    });
}

// اجرای پس از بارگذاری صفحه
document.addEventListener('DOMContentLoaded', function() {
    createStickers();
    
    // فعال‌سازی اسکرول نرم برای لینک‌های داخلی
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function(e) {
            e.preventDefault();
            const targetId = this.getAttribute('href');
            if (targetId === '#') return;
            
            const targetElement = document.querySelector(targetId);
            if (targetElement) {
                window.scrollTo({
                    top: targetElement.offsetTop - 80,
                    behavior: 'smooth'
                });
            }
        });
    });
});