# SHADOW GUARD PRO — Android project

This is a Kivy rewrite of the original Tkinter desktop program. Tkinter is not suitable for packaging as a normal Android APK, so the interface was ported to Kivy.

## What's included
- Arabic default interface and an Arabic/English toggle.
- Password strength checker (test passwords only).
- Secure random password generator.
- URL validation and local warning indicators.
- Optional URLhaus lookup using an API key entered in the app.
- Account-security checklist.
- JSON report saved in the app's private storage.

## Important limitations
- A URLhaus "no results" response means only that URLhaus did not list that exact URL. It does NOT prove the site is safe.
- URLhaus focuses on malicious URLs; it is not a complete phishing detector.
- The app does not protect accounts automatically and does not replace device security.
- Do not enter real account passwords. Do not share API keys. The key is entered locally in the URL scanner and is not embedded in the APK.

## Build an APK
This project includes a GitHub Actions workflow. Upload the project folder to a new GitHub repository, then open the **Actions** tab and run **Build Android APK**. The workflow uses Buildozer on Ubuntu and publishes the APK as a downloadable workflow artifact.

Buildozer requires Linux; it is not built directly by Pydroid 3 on Android.

## Arabic text
The app includes `arabic-reshaper` and `python-bidi` in the Buildozer requirements to improve Arabic shaping and right-to-left display.
