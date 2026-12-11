# Państwa Miasta Website

Oficjalny landing page gry **Państwa Miasta**.

Publiczny adres:

```text
https://pawelwielga.github.io/panstwa-miasta-website/
```

## Co zawiera strona

- opis gry i potwierdzonych funkcji aplikacji na Androida,
- pełną wersję aplikacji dostępną w Google Play,
- lokalną rozgrywkę przez Wi-Fi lub hotspot,
- tryb online z hostem Android i klientem WWW,
- proces tworzenia pokoju, rundy, oceniania i wyników,
- aktualne zrzuty ekranu z interfejsu aplikacji Android,
- FAQ, metadane SEO, Open Graph, favicon, `robots.txt` i `sitemap.xml`,
- publiczną politykę prywatności pod niezmiennym adresem `/privacy-policy/`.

Pełna wersja aplikacji na Androida jest dostępna w Google Play:

```text
https://play.google.com/store/apps/details?id=app.dihor.panstwamiasta
```

Produkcyjny klient WWW jest wdrożony pod adresem:

```text
https://pawelwielga.github.io/panstwa-miasta-play/
```

Landing przedstawia wersję sklepową jako pełne wydanie dostępne publicznie i nie używa już komunikacji z etapu otwartej bety.

## Technologia

Strona jest lekka i statyczna:

- semantyczny HTML5,
- CSS bez frameworka,
- niewielki, natywny JavaScript dla menu mobilnego i nagłówka,
- brak zależności produkcyjnych i zewnętrznych fontów,
- publikacja bezpośrednio z katalogu głównego przez GitHub Pages.

## Struktura

```text
.
├── .github/workflows/validate-site.yml
├── assets/
│   ├── screenshots/
│   ├── favicon.svg
│   ├── logo-mark.svg
│   └── og-image.svg
├── docs/
│   ├── privacy-policy.md
│   └── screenshots/
├── privacy-policy/
│   ├── de/index.html
│   ├── index.html
│   └── styles.css
├── tests/
│   └── validate_site.py
├── .nojekyll
├── index.html
├── robots.txt
├── script.js
├── sitemap.xml
└── styles.css
```

## Uruchomienie lokalne

```bash
python3 -m http.server 8080
```

Następnie otwórz:

```text
http://localhost:8080
```

Nie otwieraj plików wyłącznie przez `file://`, ponieważ ścieżki i zachowanie nawigacji mogą różnić się od hostingu HTTP.

## Kontrole

```bash
python3 tests/validate_site.py
node --check script.js
```

Walidator bez zewnętrznych zależności sprawdza między innymi:

- wymagane pliki,
- pojedynczy nagłówek `h1`, język dokumentu i metadane,
- brak przekierowania strony głównej,
- poprawność linków lokalnych i kotwic,
- stały adres polityki prywatności,
- standardowy adres projektu GitHub Pages,
- obecność dokładnego adresu aplikacji w Google Play,
- brak nieaktualnych komunikatów o becie lub „Wkrótce w Google Play”,
- obecność właściwego produkcyjnego adresu klienta WWW,
- brak starego, niewdrożonego adresu klienta,
- opis PeerJS/WebRTC i GitHub Pages w publicznej polityce prywatności.

Workflow `Validate static site` uruchamia te kontrole dla Pull Requestów oraz pushy do `main` i branchy `feature/**`.

## GitHub Pages

Strona korzysta z dotychczasowej konfiguracji GitHub Pages:

1. **Source:** `Deploy from a branch`.
2. **Branch:** `main`.
3. **Folder:** `/ (root)`.

Aktualny publiczny adres:

```text
https://pawelwielga.github.io/panstwa-miasta-website/
```

Własna domena nie jest obecnie wymagana ani konfigurowana. Pliku `CNAME` nie należy dodawać, dopóki rekord DNS i ustawienie **Custom domain** nie będą gotowe.

## Polityka prywatności

Publiczny adres pozostaje bez zmian:

```text
https://pawelwielga.github.io/panstwa-miasta-website/privacy-policy/
```

Pod tym adresem dostępna jest polska wersja wraz z odnośnikiem „Deutsch” do niemieckiej wersji pod `/privacy-policy/de/`.

Polityka opisuje rozgrywkę przez LAN lub hotspot, sygnalizację PeerJS, szyfrowane połączenia WebRTC z opcjonalnym pośrednictwem ExpressTURN, hosting klienta WWW w GitHub Pages oraz reklamy Google AdMob. Obie wersje uwzględniają uprawnienie `FOREGROUND_SERVICE_CONNECTED_DEVICE`.

## Powiązane repozytoria

- [`PawelWielga/panstwa-miasta`](https://github.com/PawelWielga/panstwa-miasta) — aplikacja Android, host i źródło prawdy dla gry.
- [`PawelWielga/panstwa-miasta-play`](https://github.com/PawelWielga/panstwa-miasta-play) — produkcyjny klient WWW dołączający do hosta Android.
