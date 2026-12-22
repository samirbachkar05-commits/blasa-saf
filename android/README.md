# بلا صف — Android shell

A thin Android wrapper around the بلا صف web app. The site's files are copied into
`app/src/main/assets/www` during the GitHub Actions build and served through
`WebViewAssetLoader`, so the app works fully offline with a normal https origin.

- App name: بلا صف
- Package: ma.blasaf.app
- Release APK: built and signed by `.github/workflows/android.yml` and attached to
  the workflow run as the `blasa-saf-release-apk` artifact.

## Versions

`android/version.properties` holds `VERSION_CODE` and `VERSION_NAME`, and the build
reads them. Bump `VERSION_CODE` by at least 1 for every APK handed to anyone:
Android only installs an update over an existing app when the new versionCode is
higher and the signing key is the same. Bump `VERSION_NAME` for the number people
see on the phone.

## Signing

The release APK is signed with the project's own release key, so updates install
over the previous APK instead of asking people to uninstall first. The key lives
only in repository secrets, never in this repository:

| Secret | What it holds |
| --- | --- |
| `ANDROID_KEYSTORE_BASE64` | the PKCS12 keystore, base64 encoded |
| `ANDROID_KEYSTORE_PASSWORD` | the keystore password |
| `ANDROID_KEY_ALIAS` | the key alias inside the keystore |
| `ANDROID_KEY_PASSWORD` | the key password |

The workflow writes the keystore to the runner's temp directory for the build and
deletes it afterwards. Losing the keystore means future builds can never update an
installed app again, so keep a copy somewhere safe and private.

External links (watiqa.ma, idarati.ma, YouTube, …) open in the phone's browser.
The downloadable forms (.pdf/.docx) are copied to the app's Downloads folder and
opened with whatever viewer the phone has.
