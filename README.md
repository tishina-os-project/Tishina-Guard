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
