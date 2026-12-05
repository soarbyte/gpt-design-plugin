<div dir="rtl">

# GPT Design

[English](README.md)

طراحی و ویرایش رابط کاربری روی بوم زنده در Codex، با پشتیبانی از فارسی و عربی، ذخیرهٔ پروژه و خروجی HTML و PNG. کلید API جداگانه لازم نیست.

</div>

![بوم GPT Design داخل Codex](docs/images/gpt-design-canvas.webp)

<div dir="rtl">

## باز کردن منوی نصب

به Codex CLI به‌روز، Git، curl و Bash نیاز داری. در ویندوز دستور را در Git Bash اجرا کن. این دستور نسخهٔ آزمایشی برنچ `installation` را اجرا می‌کند.

</div>

```bash
bash -c 'installer=$(curl -fsSL https://raw.githubusercontent.com/soarbyte/gpt-design-plugin/installation/scripts/gpt-design.sh) && test -n "$installer" && bash -c "$installer"'
```

<div dir="rtl">

می‌تونی [کد اسکریپت](scripts/gpt-design.sh) رو قبل از اجرا ببینی. دستور بالا اسکریپت رو کامل می‌گیره و بدون ذخیرهٔ فایل نصب اجرا می‌کنه.

- **۱. نصب:** فهرست گیت‌هاب و بستهٔ محلی GPT Design رو اضافه می‌کنه.
- **۲. اتصال:** مسیر اتصال App ثبت‌شدهٔ Sites در برنامهٔ دسکتاپ رو نشون می‌ده.
- **۳. آپدیت:** برنچ یا تگ نصب‌شده رو تازه می‌کنه و بسته رو دوباره نصب می‌کنه.
- **۴. حذف:** پس از تأیید، بسته و فهرست محلی رو برمی‌داره. پروژه‌ها و مجوز App حذف نمی‌شن.

## اتصال و استفاده

با حسابی که اجازهٔ استفاده از App رو داره، Codex یا ChatGPT دسکتاپ رو باز کن. در **Plugins** فهرست GPT Design رو انتخاب کن، **GPT Design** رو باز کن و اگه گزینهٔ **Connect** دیدی بزن. بعد یه چت جدید باز کن و درخواست طراحی بده.

نصب ترمینال به App موجود در Sites ارجاع می‌ده، اما App رو برای همه منتشر نمی‌کنه و دسترسی جدید نمی‌ده. اگر App نمایش داده نشد، باید دسترسی همون حساب از مسیر رسمی App بررسی بشه. نصب‌کننده رمز یا توکن نمی‌گیره.

[نسخه‌ها](https://github.com/soarbyte/gpt-design-plugin/releases) · [گزارش مشکل](https://github.com/soarbyte/gpt-design-plugin/issues)

</div>
