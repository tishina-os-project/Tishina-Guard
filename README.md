# Tishina Guard v1.0

**Local Security & Network Auditor by Georgi Penchev**

[English](#english) · [Български](#български)

## English

Tishina Guard is a portable, read-only Windows security and network inventory with a local, bilingual web report. It uses Python 3.12's standard library and built-in Windows PowerShell networking commands. It does not install an agent, change system settings, send data to a service, or actively probe the network.

### What it shows

- Windows Firewall Domain, Private, and Public profile status.
- TCP listening ports and established connections to globally routable remote IP addresses, with process names and PIDs.
- Default gateway routes and the existing IPv4/IPv6 neighbor cache (ARP/neighbor entries).
- Current-user and machine `Run` / `RunOnce` registry entries and Startup folder items.
- A transparent security score, risk observations, collection errors, and a standalone HTML download. Switch between English and Bulgarian at any time, including in the saved report.

This is a snapshot, not an exhaustive audit. The neighbor cache can contain stale entries and cannot show every connected device. Default routes may belong to VPNs or virtual adapters. The TCP inventory excludes UDP and local/private remote connections; process names may be unavailable due to permissions or process termination. The startup inventory does not include scheduled tasks, services, other users, or all possible persistence mechanisms. `RunOnce` entries may not actually run in every circumstance.

### Requirements and usage

- Windows with Windows PowerShell 5.1 and the built-in NetSecurity and NetTCPIP modules.
- Python **3.12** for running from source. No Python packages are required at runtime.
- A modern browser with JavaScript enabled.

Download or clone [tishina-os-project/Tishina-Guard](https://github.com/tishina-os-project/Tishina-Guard), then run from the project directory:

```powershell
py -3.12 .\tishina_guard.py
```

The application collects a snapshot, starts a local HTTP server on `127.0.0.1` using a random port and an unguessable report URL, and opens it in your browser. If the browser does not open, copy the URL from the console. Use **Save HTML report** to download a self-contained HTML file. Press **Ctrl+C** in the console to stop the server. Restart the application to refresh the snapshot.

An administrator account may expose more information, but is not required by the application. Windows configuration and permissions can prevent individual queries from succeeding: failures are displayed in the report, and the score is withheld rather than treating missing data as safe.

### Security score

The score is an intentionally limited heuristic, **not a security guarantee**:

1. Start at 100.
2. Subtract 20 for each disabled firewall profile.
3. Subtract 10 for each distinct TCP port among 21, 23, 135, 139, 445, 3389 and 5900 listening on all IPv4 or IPv6 addresses, up to 30 points.
4. Clamp the result to 0–100. If any collection fails or a firewall profile is missing, the score is unavailable.

The port check does not determine actual internet exposure or firewall rules; investigate warnings in context. A high score does not rule out vulnerabilities, malware, or configuration issues.

### Privacy and safety

Collection is local and read-only; there are no pings, port scans, remote APIs, tracking, or external assets. The loopback server is accessible to local software and serves the report only at its random URL; it is not an authentication boundary against other users or malicious local processes. Firewall profiles, connections, process names, addresses, startup commands, and error messages can be sensitive. Keep the console URL and saved reports private and inspect a report before sharing. Browser extensions can also access pages you open.

### Build a portable executable

Building requires Python 3.12, pip, and [PyInstaller](https://pyinstaller.org/) (a third-party **build-time** tool, not a runtime dependency). Install it in your build environment, then run:

```powershell
py -3.12 -m pip install pyinstaller
.\build.bat
```

The result is `dist\Tishina-Guard.exe`. Build on Windows for Windows; the executable bundles Python and the report template. It still requires Windows PowerShell and the system modules described above. Distribute the license with the executable.

### Tests

```powershell
py -3.12 -m unittest discover -s tests -v
```

### License

MIT. See [LICENSE](LICENSE). Provided as-is; review results independently before making security decisions.

---

## Български

Tishina Guard е преносим инструмент за инвентаризация на сигурността и мрежата на Windows, който работи само за четене и предоставя локален двуезичен уеб отчет. Използва стандартната библиотека на Python 3.12 и вградените мрежови команди на Windows PowerShell. Не инсталира агент, не променя системни настройки, не изпраща данни към услуга и не сканира активно мрежата.

### Какво показва

- Състоянието на профилите Domain, Private и Public на Windows Firewall.
- Слушащите TCP портове и активните връзки към глобално маршрутизируеми отдалечени IP адреси, с имена и идентификатори на процесите.
- Маршрутите към шлюзовете по подразбиране и наличния IPv4/IPv6 кеш на съседите (ARP/neighbor).
- Записи `Run` / `RunOnce` в регистъра и елементи в папките Startup за текущия потребител и системата.
- Прозрачна оценка на сигурността, предупреждения, грешки при събирането и изтегляне на самостоятелен HTML отчет. Езикът може да се превключва и в запазения отчет.

Това е моментна снимка, а не изчерпателен одит. Кешът на съседите може да съдържа остарели записи и не показва непременно всички свързани устройства. Маршрутите по подразбиране може да са за VPN или виртуални адаптери. TCP инвентаризацията не включва UDP и връзки към локални/частни отдалечени адреси; имена на процеси може да липсват заради права или приключили процеси. Списъкът за стартиране не включва планирани задачи, услуги, други потребители или всички възможни механизми за стартиране. Записите `RunOnce` не винаги се изпълняват.

### Изисквания и стартиране

- Windows с Windows PowerShell 5.1 и вградените модули NetSecurity и NetTCPIP.
- Python **3.12** за стартиране от изходния код. Не са необходими Python пакети по време на работа.
- Съвременен браузър с включен JavaScript.

Изтеглете или клонирайте [tishina-os-project/Tishina-Guard](https://github.com/tishina-os-project/Tishina-Guard) и изпълнете в папката на проекта:

```powershell
py -3.12 .\tishina_guard.py
```

Приложението събира моментна снимка, стартира локален HTTP сървър на `127.0.0.1` със случаен порт и непредвидим адрес на отчета и го отваря в браузъра. Ако браузърът не се отвори, копирайте адреса от конзолата. С бутона **Запази HTML отчета** изтегляте самостоятелен HTML файл. Спрете сървъра с **Ctrl+C** в конзолата. За нова снимка рестартирайте приложението.

Администраторски права може да дадат достъп до повече информация, но не са задължителни за приложението. Настройките и правата в Windows могат да попречат на отделни заявки: грешките се показват в отчета и оценката не се изчислява, вместо липсващите данни да се приемат за безопасни.

### Оценка на сигурността

Оценката е умишлено ограничена евристика, **не гаранция за сигурност**:

1. Започва от 100.
2. Изважда 20 за всеки изключен профил на защитната стена.
3. Изважда 10 за всеки различен TCP порт от 21, 23, 135, 139, 445, 3389 и 5900, който слуша на всички IPv4 или IPv6 адреси, до максимум 30 точки.
4. Ограничението е 0–100. При неуспешно събиране или липсващ профил оценката не е налична.

Проверката на портовете не определя реалната им достъпност от интернет или правилата на защитната стена; разглеждайте предупрежденията в контекст. Високата оценка не изключва уязвимости, зловреден софтуер или проблеми с настройките.

### Поверителност и безопасност

Събирането е локално и само за четене; няма ping, сканиране на портове, външни API, проследяване или външни ресурси. Сървърът на loopback интерфейса е достъпен за локален софтуер и предоставя отчета само на случайния адрес; това не е граница за удостоверяване срещу други потребители или злонамерени локални процеси. Профилите на защитната стена, връзките, имената на процеси, адресите, командите за стартиране и съобщенията за грешки може да са чувствителни. Пазете адреса в конзолата и запазените отчети и ги преглеждайте преди споделяне. Разширенията на браузъра също могат да имат достъп до отворените страници.

### Компилиране на преносим изпълним файл

За компилиране са необходими Python 3.12, pip и [PyInstaller](https://pyinstaller.org/) (външен инструмент **само за компилиране**, не зависимост по време на работа). Инсталирайте го в средата за компилиране и изпълнете:

```powershell
py -3.12 -m pip install pyinstaller
.\build.bat
```

Резултатът е `dist\Tishina-Guard.exe`. Компилирайте в Windows за Windows; изпълнимият файл съдържа Python и шаблона на отчета. Описаните по-горе Windows PowerShell и системни модули все още са необходими. Разпространявайте лиценза заедно с изпълнимия файл.

### Тестове

```powershell
py -3.12 -m unittest discover -s tests -v
```

### Лиценз

MIT. Вижте [LICENSE](LICENSE). Софтуерът се предоставя без гаранции; проверявайте резултатите самостоятелно, преди да вземете решения за сигурността.
🔍 Tishina Guard v1.0 — Local Windows Security & Network Auditor

Author / Създател: Georgi Penchev (Георги Пенчев)

🇬🇧 English — Installation & Detailed User Guide


1. Overview

Tishina Guard is a lightweight, 100% read-only, zero-dependency local security and network auditor for Windows. It inspects your computer and local network without modifying any system settings or sending a single byte of data to the cloud, generating a clear bilingual (EN / BG) HTML security report.

2. How to Install & Launch


Option A: Portable Executable (No Installation Required — Recommended)

1. Go to the Releases section on the right side of this GitHub page.
2. Download the standalone executable Tishina-Guard.exe (7.5 MB).
3. Double-click Tishina-Guard.exe to run the audit immediately (if Windows SmartScreen shows a notice because the open-source binary is unsigned, click More info -> Run anyway).
4. (Optional) Right-click Tishina-Guard.exe -> Run as administrator if you want Windows to display the process names of low-level system services (PID 4 / System).

Option B: Run from Python Source Code

1. Ensure Python 3.10+ is installed on Windows.
2. Download or clone this repository and run:bash
python tishina_guard.py
Използвайте кода внимателно.
3. To compile your own standalone executable, run build.bat (requires pyinstaller).

3. Detailed Step-by-Step Usage


Step 1: Automatic Read-Only Local Scan

1. When you launch Tishina-Guard.exe, a console window appears (Collecting read-only local inventory...) while the program safely reads your system and network state in 3–5 seconds.
2. It starts a temporary local web server bound strictly to 127.0.0.1 (localhost), protected by a cryptographically random one-time URL token, and opens your default web browser automatically.

Step 2: Switch Interface Language (EN / БГ)

• Click the БГ or EN toggle button in the top-right corner of the report to switch all headings, tables, and security warnings between Bulgarian and English in real time.

Step 3: Understand Your Security Score (0 – 100) & Warnings

• Security Score Card: Displays an overall score out of 100 based on detected configuration risks.
• Warnings & Recommendations: Highlights actionable security issues right at the top — such as disabled Windows Firewall profiles (Domain, Private, or Public) or sensitive TCP ports (135, 445, 3389) listening on all network interfaces (0.0.0.0).

Step 4: Inspect the 4 Detailed Audit Tables

1. Windows Firewall Profiles: Checks whether the Domain, Private, and Public firewall profiles are Enabled or Disabled.
2. Open Ports (Listen) & Active Connections (Established): Lists every open TCP port, remote IP address, and the exact program/process name holding the connection so you can easily spot unfamiliar background apps.
3. Local Network & Router (Default Gateway & ARP): Displays your router's IP address and all reachable/cached devices (IP and MAC addresses) connected to your local Wi-Fi or LAN.
4. Startup Programs: Lists applications configured to start automatically when Windows boots.

Step 5: Save & Export the HTML Security Report

• Click Save HTML report at the top of the dashboard to download a standalone .html file (Tishina-Guard-report.html). You can open this report offline on any computer or smartphone, archive it, or deliver it directly to a client as a professional security audit document.

Step 6: Clean Shutdown

• Switch back to the black console window of Tishina-Guard.exe and press Ctrl + C (or close the window with ×) to immediately stop the local web server and free all memory.

🇧🇬 Български — Начин на инсталация и подробно ръководство за работа


1. Общ преглед

Tishina Guard е лек, преносим (portable) инструмент с отворен код за локален одит на сигурността и мрежата под Windows. Програмата работи 100% локално и само за четене (не променя никакви настройки по компютъра и не изпраща нито един байт данни в интернет) и генерира прегледен HTML отчет на български и английски език.

2. Как се инсталира и стартира


Вариант А: Преносим файл без инсталация (Препоръчително)

1. Отворете секцията Releases вдясно на тази страница в GitHub.
2. Изтеглете самостоятелния изпълним файл Tishina-Guard.exe (7.5 MB).
3. Щракнете два пъти върху Tishina-Guard.exe, за да стартирате проверката веднага (ако Windows SmartScreen покаже предупреждение за неподписан файл с отворен код, натиснете Повече информация / More info -> Изпълни въпреки това / Run anyway).
4. (По желание) Щракнете с десен бутон върху Tishina-Guard.exe -> Изпълни като администратор (Run as administrator), за да може Windows да покаже имената и на системните процеси.

Вариант Б: Стартиране директно от Python код

1. Уверете се, че имате инсталиран Python 3.10+.
2. Изтеглете файловете от репозиторито и изпълнете:bash
python tishina_guard.py
Използвайте кода внимателно.
3. За да компилирате самостоятелен .exe файл сами, стартирайте build.bat.

3. Подробно ръководство за работа (стъпка по стъпка)


Стъпка 1: Автоматично локално сканиране

1. При стартиране на Tishina-Guard.exe се отваря конзолен прозорец (Collecting read-only local inventory...), докато програмата събира данните за 3–5 секунди без да променя нищо по системата.
2. Стартира се временен локален уеб сървър само на вашия компютър (127.0.0.1), защитен с еднократен таен токен в адреса, и автоматично се отваря вашият браузър.

Стъпка 2: Смяна на езика (БГ / EN)

• Натиснете бутона БГ или EN горе вдясно в отчета, за да превключите целия интерфейс, таблиците и предупрежденията на български или английски език в реално време.

Стъпка 3: Разчитане на оценката за сигурност (0 – 100) и предупрежденията

• Оценка за сигурност (Security Score): Показва общ резултат от 0 до 100 точки според откритите рискове в конфигурацията.
• Предупреждения (Warnings): Извежда най-важните проблеми най-отгоре — например изключен профил на защитната стена на Windows (Domain, Private или Public) или чувствителни отворени портове (135, 445, 3389), които слушат на всички мрежови интерфейси.

Стъпка 4: Преглед на 4-те подробни таблици в отчета

1. Защитна стена на Windows (Firewall Profiles): Показва дали профилите Domain, Private и Public са включени (Enabled) или изключени (Disabled).
2. Отворени портове (Listen) и активни връзки (Established): Показва всеки отворен порт, външния IP адрес и точното име на програмата/процеса, който държи връзката, за да откриете лесно непознати или съмнителни фонови програми.
3. Локална мрежа и рутер (Default Gateway и ARP): Показва IP адреса на вашия рутер и всички активни устройства (IP и MAC адреси), закачени в локалната Wi-Fi/LAN мрежа.
4. Стартиращи програми (Startup Programs): Изброява програмите, настроени да се пускат автоматично при включване на Windows.

Стъпка 5: Запазване и предаване на HTML отчет на клиент

• Натиснете бутона Save HTML report горе в отчета, за да запазите самостоятелен файл (Tishina-Guard-report.html). Той може да се отваря офлайн на всеки компютър или телефон, да се архивира или да се предава директно на клиент като официален одитен доклад.

Стъпка 6: Пълно спиране на програмата

• Върнете се в черния конзолен прозорец на Tishina-Guard.exe и натиснете Ctrl + C (или затворете прозореца с ×), за да спрете локалния сървър напълно и да освободите паметта.
