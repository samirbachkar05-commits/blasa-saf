# بلا صف — Android shell

A thin Android wrapper around the بلا صف web app. The site's files are copied into
`app/src/main/assets/www` during the GitHub Actions build and served through
`WebViewAssetLoader`, so the app works fully offline with a normal https origin.

- App name: بلا صف
- Package: ma.blasaf.app
- Debug APK: built by `.github/workflows/android.yml` and attached to the workflow run
  as the `blasa-saf-debug-apk` artifact.

External links (watiqa.ma, idarati.ma, YouTube, …) open in the phone's browser.
The downloadable forms (.pdf/.docx) are copied to the app's Downloads folder and
opened with whatever viewer the phone has.
