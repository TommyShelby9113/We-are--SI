# app.py
from flask import Flask, render_template, request, jsonify, session
import os
import numpy as np
from tensorflow.keras.models import load_model
from PIL import Image
import openai
import json

app = Flask(__name__)
app.secret_key = 'your_secret_key_here'
app.config['UPLOAD_FOLDER'] = 'static/uploads/'

# --- بخش 1: بارگذاری مدل CNN (برای تشخیص سرطان پوست) ---
CNN_MODEL_PATH = 'models/skin_cancer_cnn.h5'
try:
    skin_cancer_model = load_model(CNN_MODEL_PATH)
    print("✅ مدل CNN با موفقیت بارگذاری شد.")
except:
    print("⚠️ مدل CNN یافت نشد. لطفا مدل را آموزش دهید.")
    skin_cancer_model = None

# لیست کلاس‌های سرطان پوست (مثال)
CANCER_CLASSES = {
    0: "ملانوم (بدخیم)",
    1: "کارسینوم سلول بازال (بدخیم)",
    2: "کارسینوم سلول سنگفرشی (بدخیم)",
    3: "خال خوش‌خیم",
    4: "کراتوز سبوره‌ای (خوش‌خیم)",
    5: "درماتوفیبروما (خوش‌خیم)"
}

# --- بخش 2: مسیر اصلی (صفحه اول) ---
@app.route('/')
def index():
    return render_template('index.html')

# --- بخش 3: پردازش آپلود عکس و تشخیص سرطان ---
@app.route('/upload', methods=['POST'])
def upload_file():
    if 'skin_image' not in request.files:
        return jsonify({'error': 'هیچ فایلی انتخاب نشده است.'})
    
    file = request.files['skin_image']
    if file.filename == '':
        return jsonify({'error': 'نام فایل خالی است.'})
    
    # ذخیره فایل
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
    file.save(filepath)
    
    # پیش‌پردازش عکس و پیش‌بینی با مدل CNN
    result = predict_skin_cancer(filepath)
    
    # ذخیره نتیجه در session برای نمایش
    session['diagnosis_result'] = result
    
    return jsonify(result)

def predict_skin_cancer(image_path):
    """تابع پیش‌بینی نوع سرطان با مدل CNN"""
    if skin_cancer_model is None:
        return {"error": "مدل تشخیص در دسترس نیست."}
    
    try:
        # بارگذاری و پیش‌پردازش تصویر
        img = Image.open(image_path).resize((224, 224))  # تغییر سایز به اندازه ورودی مدل
        img_array = np.array(img) / 255.0  # نرمال‌سازی
        img_array = np.expand_dims(img_array, axis=0)  # افزودن بعد batch
        
        # پیش‌بینی
        predictions = skin_cancer_model.predict(img_array)
        confidence = np.max(predictions) * 100  # درصد اطمینان
        class_idx = np.argmax(predictions)  # ایندکس کلاس پیش‌بینی‌شده
        
        # نتیجه
        result = {
            "class_name": CANCER_CLASSES.get(class_idx, "ناشناخته"),
            "confidence": round(confidence, 2),
            "is_malignant": "بدخیم" if class_idx < 3 else "خوش‌خیم",  # فرض: 3 کلاس اول بدخیم هستند
            "image_url": image_path
        }
        return result
    except Exception as e:
        return {"error": f"خطا در پردازش تصویر: {str(e)}"}

# --- بخش 4: چت‌بات پزشکی (با OpenAI API) ---
openai.api_key = 'your-openai-api-key-here'  # کلید API خود را قرار دهید

@app.route('/chat', methods=['POST'])
def medical_chat():
    user_message = request.json.get('message', '')
    
    # سیستم پرامپت برای تخصص پزشکی
    system_prompt = """
    شما SI-Medical-AI هستید، یک دستیار هوش مصنوعی متخصص در پزشکی. 
    شما باید تنها در حوزه سلامت، بیماری‌ها، داروها و مشاوره پزشکی عمومی پاسخ دهید.
    هرگز برای مشکلات جدی جایگزین پزشک نشوید و همیشه به مراجعه به پزشک تأکید کنید.
    """
    
    try:
        response = openai.ChatCompletion.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_message}
            ],
            temperature=0.7,
            max_tokens=500
        )
        reply = response.choices[0].message.content
        return jsonify({'reply': reply})
    except Exception as e:
        return jsonify({'error': str(e)})

# --- بخش 5: سیستم تعیین دوز دارو (بر اساس ژنتیک) ---
@app.route('/calculate_dose', methods=['POST'])
def calculate_dose():
    data = request.json
    weight = float(data.get('weight', 60))
    age = int(data.get('age', 30))
    genetic_marker = data.get('genetic_marker', 'normal')  # مثلا: 'slow_metabolizer', 'fast_metabolizer'
    drug_name = data.get('drug_name', 'Warfarin')
    
    # محاسبه دوز بر اساس منطق ساده (این بخش باید با داده‌های واقعی جایگزین شود)
    base_dose = 5.0  # دوز پایه
    if genetic_marker == 'slow_metabolizer':
        dose = base_dose * 0.5  # کاهش دوز برای متابولیسم آهسته
    elif genetic_marker == 'fast_metabolizer':
        dose = base_dose * 1.5  # افزایش دوز برای متابولیسم سریع
    else:
        dose = base_dose
    
    # تنظیم بر اساس وزن و سن (قوانین نمونه)
    dose = dose * (weight / 70)  # نرمال‌سازی بر اساس وزن 70 کیلوگرم
    if age > 65:
        dose = dose * 0.8  # کاهش دوز برای سالمندان
    
    result = {
        "drug": drug_name,
        "recommended_dose_mg": round(dose, 2),
        "genetic_marker": genetic_marker,
        "notes": "⚠️ این محاسبه صرفاً نمونه است. برای دوز دقیق حتماً با پزشک مشورت کنید."
    }
    return jsonify(result)

if __name__ == '__main__':
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    app.run(debug=True, host='0.0.0.0', port=5000)