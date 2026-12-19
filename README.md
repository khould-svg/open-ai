# مساعد PDF — RAG

تطبيق محلي لرفع ملف PDF، واسترجاع المقاطع الأكثر صلة بالسؤال، وإظهار مصدر كل مقطع (اسم الملف ورقم الصفحة). يعمل الاسترجاع دون اتصال؛ ويمكن تفعيل توليد الإجابات عبر Ollama محليًا أو OpenAI اختياريًا.

> الملفات الممسوحة ضوئيًا التي لا تحتوي على نص قابل للاستخراج لا تعمل حاليًا؛ دعم OCR غير مفعّل.

## التشغيل محليًا على Windows

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
streamlit run app/interface/chatbot.py
```

افتح `http://localhost:8501`، وارفع `data/pdfs/practice.pdf` أو أي ملف PDF نصي، ثم اطرح سؤالًا عن محتواه. عند عدم إعداد مزود لغوي، يعرض التطبيق المقاطع المسترجعة مباشرة بدلًا من توليد إجابة.

### تفعيل الإجابات المولّدة عبر Ollama

ثبّت Ollama وشغّله على جهازك، ثم حمّل نموذجًا مثل `llama3.2`. في نافذة PowerShell نفسها التي ستشغّل منها التطبيق:

```powershell
$env:LLM_PROVIDER = "ollama"
$env:OLLAMA_BASE_URL = "http://localhost:11434"
$env:OLLAMA_MODEL = "llama3.2"
streamlit run app/interface/chatbot.py
```

### تفعيل OpenAI API

النشر أونلاين على Streamlit Community Cloud:

1. ارفع المشروع إلى مستودع GitHub.
2. في Streamlit Community Cloud اختر المستودع، والفرع، وملف التشغيل `app/interface/chatbot.py`.
3. من إعدادات التطبيق افتح **Secrets** وأضف:

   ```toml
   LLM_PROVIDER = "openai"
   OPENAI_API_KEY = "ضع-مفتاحًا-جديدًا-هنا"
   OPENAI_MODEL = "gpt-4o-mini"
   OPENAI_ALLOW_PDF_CONTEXT = true
   ```

التطبيق يقرأ أسرار Streamlit مباشرة، ويستخدم OpenAI افتراضيًا بدل وضع الاستخراج. موافقة `OPENAI_ALLOW_PDF_CONTEXT = true` تسمح بإرسال السؤال والمقاطع المسترجعة فقط إلى OpenAI؛ لا يُرسل ملف PDF كاملًا. لا تضع المفتاح في مستودع GitHub أو ترسله في المحادثات.

للتشغيل المحلي، انسخ `.env.example` إلى `.env` واستخدم المتغيرات نفسها بصيغة `NAME=value`، ثم أعد تشغيل Streamlit. ملف `.env` مستثنى من Git.

`OPENAI_ALLOW_PDF_CONTEXT=true` موافقة صريحة: عند طرح سؤال، يرسل التطبيق السؤال والمقاطع المسترجعة فقط إلى OpenAI عبر `https://api.openai.com/v1/chat/completions`؛ لا يرسل ملف PDF كاملًا. اتركها `false` إن لم توافق على إرسال هذه المقاطع. لا تحفظ المفتاح في الكود أو Git، ولا ترسله في المحادثات. إذا سبق إرسال مفتاح حقيقي، أبطله وأنشئ مفتاحًا بديلًا.

## التشغيل باستخدام Docker Compose

التشغيل الأساسي لا يحتاج إلى Ollama:

```powershell
Copy-Item .env.example .env
docker compose up --build
```

افتح `http://localhost:8501`. لتشغيل Ollama كخدمة Docker أيضًا، عدّل `.env` واجعل `LLM_PROVIDER=ollama` و`OLLAMA_BASE_URL=http://ollama:11434`، ثم شغّل:

```powershell
docker compose --profile llm up --build -d
docker compose exec ollama ollama pull llama3.2
```

بعد تنزيل النموذج، ارفع ملف PDF واسأله. أول تشغيل للنموذج قد يستغرق وقتًا لتنزيله. إيقاف الخدمات:

```powershell
docker compose --profile llm down
```

لتشغيل OpenAI مع Docker، أضف في `.env` القيم التالية، ثم أعد تشغيل التطبيق بـ `docker compose up --build -d`:

```dotenv
LLM_PROVIDER=openai
OPENAI_API_KEY=ضع-المفتاح-الجديد-هنا
OPENAI_ALLOW_PDF_CONTEXT=true
```

المقاطع المسترجعة والسؤال سيُرسلان إلى OpenAI عند تفعيل هذا الخيار. لا تشارك ملف `.env` أو المفتاح.

## الاختبارات

```powershell
python -m pip install pytest
python -m pytest -q
```

## الإعدادات

| المتغير | الافتراضي | الوصف |
| --- | --- | --- |
| `MAX_UPLOAD_SIZE_MB` | `50` | أقصى حجم لملف PDF مرفوع بالميغابايت |
| `LLM_PROVIDER` | تلقائي | `openai` أو `ollama` أو `offline`؛ يختار OpenAI إذا وُجد المفتاح |
| `OPENAI_API_KEY` | فارغ | مفتاح API محلي؛ لا تضعه في الكود أو Git |
| `OPENAI_ALLOW_PDF_CONTEXT` | `false` | موافقة صريحة قبل إرسال المقاطع إلى OpenAI |
| `OLLAMA_BASE_URL` | فارغ | عنوان Ollama؛ اتركه فارغًا لاستخدام وضع الاسترجاع فقط |
| `OLLAMA_MODEL` | `llama3.2` | اسم النموذج في Ollama |
| `OLLAMA_TIMEOUT_SECONDS` | `120` | مهلة انتظار استجابة Ollama |
