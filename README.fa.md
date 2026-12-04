<div dir="rtl">

# GPT Design

[English](README.md)

طراحی و ویرایش رابط کاربری روی بوم زنده داخل Codex؛ با پشتیبانی از فارسی و عربی، ذخیرهٔ پروژه و خروجی HTML و PNG. کلید API جداگانه لازم نیست.

</div>

![بوم GPT Design داخل Codex](docs/images/gpt-design-canvas.webp)

<div dir="rtl">

## نصب در Codex (نسخهٔ آزمایشی برنچ installation)

به Codex CLI به‌روز، Git، curl و Bash نیاز داری. در ویندوز، دستور را در Git Bash اجرا کن و مطمئن شو دستور Codex در همان محیط کار می‌کند.

</div>

```sh
curl -fsSL https://raw.githubusercontent.com/soarbyte/gpt-design-plugin/installation/scripts/gpt-design.sh -o gpt-design.sh && bash gpt-design.sh install --ref installation
```

<div dir="rtl">

می‌تونی [کد اسکریپت](scripts/gpt-design.sh) رو قبل از اجرا ببینی. اسکریپت پلاگین رو نصب می‌کنه، در صورت نیاز ورود رسمی به ChatGPT رو باز می‌کنه و بعد از Codex می‌خواد مجوز سرویس GPT Design رو بگیره. ورود به حساب و مجوز سرویس دو مرحلهٔ جدا هستن و تأییدشون توی مرورگر با خودته. اسکریپت رمز یا توکن حساب رو نمی‌خونه.

سرویس فعلاً روش ثبت کلاینتی که Codex CLI آزمایش‌شده بپذیره ارائه نمی‌ده. اگر خطای ثبت کلاینت گرفتی، نصب باقی می‌مونه ولی اتصال برقرار نشده. برای نصب بدون باز شدن مرورگر از `install --no-login` استفاده کن. بعد از آماده شدن کلاینت OAuth سازگار، با `bash gpt-design.sh connect` دوباره اتصال رو امتحان کن.

این دستور پلاگین رو در Codex نصب می‌کنه، نه در ChatGPT وب یا موبایل. نصب توی وب و موبایل به مسیر توزیع پشتیبانی‌شده در ChatGPT نیاز داره.

## استفاده

یک چت تازه در Codex باز کنید، **GPT Design** را فعال کنید و در صورت درخواست، وارد سرویس شوید. سپس طرح موردنظرتان را توضیح دهید:

> صفحهٔ اصلی یک فروشگاه میوه برای آیفون را فارسی و راست‌به‌چپ طراحی کن.

تغییرات را در همان چت بخواهید و از بوم خروجی بگیرید.

## به‌روزرسانی یا حذف

</div>

```sh
bash gpt-design.sh update
bash gpt-design.sh uninstall
```

<div dir="rtl">

به‌روزرسانی از همون برنچ یا تگی انجام می‌شه که موقع نصب انتخاب کردی. بعد از آپدیت چت تازه باز کن. حذف، پلاگین و فهرست محلی GPT Design رو از این نصب Codex برمی‌داره؛ از حساب خارجت نمی‌کنه، مجوز سرویس رو لغو نمی‌کنه و پروژه‌هات رو پاک نمی‌کنه.

[نسخه‌ها](https://github.com/soarbyte/gpt-design-plugin/releases) · [گزارش مشکل](https://github.com/soarbyte/gpt-design-plugin/issues)

</div>
