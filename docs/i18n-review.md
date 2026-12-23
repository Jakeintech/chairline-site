# Translation review

**The German, Spanish, French, Italian, Japanese, Brazilian Portuguese and Simplified Chinese pages are machine-assisted
translations and have not been read by a native speaker.** English is the source and governs. Every translated privacy policy
and terms page says so in its footer. Have a native reader go through each language before relying on it, starting with the
privacy policy and the terms.

How they were made: written from the English strings in `i18n/en.json`, using the game's own words for the game's own things
(`docs/localization/glossary-<tag>.md` in the game repo, and the game's string tables for the labels the pages quote:
Build, Ski run, Chairlift, Draw runs, Test new lifts first, Settings) and the store copy's wording for the product
(`appstore/locales/<locale>.json`). The game's tables are themselves machine-assisted and not native-reviewed
(`docs/localization/README.md`, "Honest status").

Checked mechanically (`python3 tools/check.py`): every key exists in every language, the inline markup matches the English, every
link and hreflang resolves, no price, nothing loads from outside. Not checked by a machine: whether the sentences read as a native
writes them, and whether the facts survived translation. The legal pages were translated sentence for sentence with no added
promises; a reader should still confirm that no sentence is stronger or weaker than the English one.

## All languages

- **Register.** The game and the store copy address the player informally (du, tú, tu, tu, você, 你; です・ます in Japanese). The
  site does the same, including on the privacy policy and terms. A native reviewer may want the formal form on the legal pages
  (Sie, usted, vous, Lei, 您). It is a one-word-class change per language, and it is the first thing to decide.
- **Apple's interface words.** The support page tells the reader where to find a crash log (Settings, Privacy & Security,
  Analytics & Improvements, Analytics Data; Share; Remove App, Delete App) and the privacy policy names iOS Settings, iCloud, App
  Store. The translated menu names were written from memory of iOS in each language, not copied from a device. **Check each on an
  iPhone set to that language.**
- **Pay-to-skip.** English "pay-to-skip" is rendered as a description (paying to skip waits) in es, fr, pt-BR, ja and zh-Hans, and
  kept as "Pay-to-skip" in de and it, which is how gamers say it there. Confirm.
- **Legal acronyms.** GDPR is written DSGVO in German and RGPD in Spanish and French, and kept as GDPR in Italian, Japanese,
  Brazilian Portuguese and Chinese; CCPA stays. No national law has been added (the Brazilian LGPD, for one, is not mentioned,
  because the English does not mention it).
- **"The Colorado Continental Divide"** is written out in each language (Continental Divide, Divisoria Continental, ligne de partage
  des eaux, spartiacque continentale, 大陸分水界, Divisória Continental, 大陆分水岭). Check the form people use.
- **Text inside `assets/og.png`** is English ("Draw the trail. Build the lift, tower by tower.") in every language. The alt text says so.

## Per language: terms to check

### German (de)
- Skigebiet (resort), Piste, Sessellift, Talstation / Bergstation, Stützen (towers), Seil, Gäste, Wertung (rating),
  Skikurs, Tageskarte, Saisonkarte: from the game glossary and store copy.
- "Raupenfahrer" for groomers (the game's word), "Pistenpflege" as the heading, "zerfahren und dann eisig" for tracked out, then icy.
- "Alpine Coaster", "Skibus", "Lodges" (store copy keeps Lodge), "Riesenrad".
- "Datenschutz" as the nav word and "Datenschutzerklärung" for the policy; the game itself says "Datenschutz".
- Name: the site uses the German store name "Chairline: Skigebiet Tycoon" in headings and titles; the og image text stays English.
- iOS: Datenschutz & Sicherheit, Analyse & Verbesserungen, Analysedaten, App entfernen, App löschen.

### Spanish (es), neutral for Spain and Mexico
- estación (resort; Mexico's store copy says "centro de esquí"), telesilla and remonte, pista, visitantes (the store pages say clientes),
  torres, cable, pueblo.
- "forfait" for day ticket (Spain; the Mexican store copy says boleto), "pase de temporada", "parking" (Spain: aparcamiento;
  Mexico: estacionamiento), "autobús lanzadera" (Mexico: de traslado), "carreteras", "pisanieves", "trilladas" / "heladas".
- tú on the legal pages. "Divisoria Continental". "Sin pagar para saltarte esperas" for pay-to-skip.
- iOS: Privacidad y seguridad, Analíticas y mejoras, Datos de analíticas, Eliminar app.

### French (fr)
- station, télésiège, remontée, piste, clients (the game's word for guests), pylônes, câble, gare du bas / du haut, forfait journée,
  forfait de la saison suivante, cours, dameurs ("Engage des dameurs"), "luge sur rails" for mountain coaster, "chalets" for lodges.
- Run colors "rond vert, carré bleu, losange noir": a French resort marks advanced runs red; the game uses the US scheme.
- tu on the legal pages; "Notes et récompenses". "ligne de partage des eaux du Colorado".
- iOS: Confidentialité et sécurité, Analyse et améliorations, Données d'analyse, Supprimer l'app. Space before ":" is an ordinary space.

### Italian (it)
- comprensorio (resort), seggiovia, impianto, pista, ospiti, piloni, fune, stazione a valle / a monte, villaggio, valutazione.
- "gattisti" for groomers, "battitura", "skipass giornalieri", "stagionali" (season passes), "rifugi" (lodge), "strada", "navetta".
- The game text avoids color words for run grades (Italian runs are blue, red, black). The home page cards say "cerchio verde,
  quadrato blu, rombo nero" because they describe the game's markers: check.
- tu on the legal pages. "spartiacque continentale". "Pay-to-skip" left in English.
- iOS: Privacy e sicurezza, Analisi e miglioramenti, Dati di analisi, Rimuovi app, Elimina app.

### Japanese (ja)
- スキー場, コース, リフト / チェアリフト, 支柱, ロープ, 下の乗り場 / 上の降り場, ゲスト, 評価, 1日券, シーズン券, レッスン,
  圧雪車の運転手, ロッジ, マウンテンコースター, シャトルバス.
- Register: です・ます throughout, including the legal pages. The privacy and terms wording (保証の否認, 開示, 個人データ) should
  be read by someone who writes Japanese app policies.
- "スタミナ制" for energy bars. "待ち時間をお金で飛ばす仕組み" for pay-to-skip.
- Hero headline is rewritten (山を下る / コースを / つくろう。) rather than translated word for word.
- The press-kit "In 100 words" heading became "紹介文" because Japanese length is counted in characters (the text is about 330).
- Fonts: system faces only (Hiragino, Yu Gothic, Meiryo, Noto Sans CJK JP if installed). Check on Windows and Android.
- iOS: プライバシーとセキュリティ, 解析と改善, 解析データ, Appを削除, 共有, メール. "Apple Account".

### Brazilian Portuguese (pt-BR)
- teleférico for the lift (the game and store word; telecadeira is European and cadeirinha is informal), "Teleférico de cadeiras"
  for the type, resort (the game) with "estação" only for lift stations, visitantes, pista, torres, cabo, vila.
- "operadores de pisa-neve", "ônibus de traslado", "ingressos diários", "passe de temporada", "lodges", "saves" (loan word).
- "você" on the legal pages. "Divisória Continental". "Pagar para pular esperas" for pay-to-skip.
- iOS: Privacidade e Segurança, Análises e Melhorias, Dados de Análise, Remover App, Apagar App.

### Simplified Chinese (zh-Hans)
- 滑雪场 / 雪场 (the game says 雪场, the store copy 度假村 and 滑雪场), 缆车 and 吊椅缆车, 雪道, 游客, 塔架, 缆绳, 下站 / 上站, 山脚小镇,
  评分, 日票, 季卡, 滑雪课, 压雪车司机, 接驳巴士, 山地过山车, 木屋餐厅 (lodge).
- 你 rather than 您 on the legal pages, following the game glossary. 大陆分水岭.
- "不能花钱跳过等待" for pay-to-skip.
- Mainland usage only; no Traditional Chinese page exists, and the game does not offer Traditional Chinese.
- Fonts: system faces only (PingFang SC, Microsoft YaHei, Noto Sans CJK SC if installed).
- iOS: 隐私与安全性, 分析与改进, 分析数据, 移除 App, 删除 App, 共享, 邮件.

## Not translated on purpose

Chairline, the email address, "Denvered", "Jake Williams", the App Store, iPhone, iCloud, GitHub, Apple, GDPR / CCPA
(localized acronym only), "JetsamEvent", "Analytics Data" and the other iOS names in the first section (translated to the iOS names).

## Added 2026-12-11: the Snowline section on the home page

Three keys, `index.sibling.title`, `index.sibling.text`, `index.sibling.links`, written in English and translated
without a native reader (machine-assisted, checked only against the glossary terms above). They point to Snowline,
the sister game, and to two English-only pages (`how-chairline-plays.html` here, the Snowline or Chairline page on
snowline-site), which the link text says are in English. Read them with the rest of each language.

## Free-start copy (2026-12-22)

The free start, Full Game and Season Pass strings (`index.once.*`, `support.buy.*`, `terms.purchase.*`, `terms.not.p`,
`press.facts.model.v`) are machine-assisted in all seven languages. A native reader should check the name of the Season Pass
in each language against the name used in the game and in App Store Connect.
