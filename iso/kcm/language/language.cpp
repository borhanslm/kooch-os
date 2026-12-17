// صفحه‌ی «زبان کوچ» در تنظیمات سیستم.
// کار اصلی را برنامه‌ی پنجره‌ی «زبان» کوچ انجام می‌دهد (main.py --person) و برای صفحه‌ی ورود kooch-language با pkexec.
#include <KPluginFactory>
#include <KQuickConfigModule>
#include <QDBusConnection>
#include <QDBusMessage>
#include <QDBusPendingCall>
#include <QFile>
#include <QProcess>
#include <QSettings>
#include <QStandardPaths>

class KoochLanguage : public KQuickConfigModule
{
    Q_OBJECT
    Q_PROPERTY(QString current READ current NOTIFY changed)
    Q_PROPERTY(bool persian READ persian CONSTANT)
    Q_PROPERTY(bool busy READ busy NOTIFY changed)
    Q_PROPERTY(bool done READ done NOTIFY changed)
    Q_PROPERTY(bool loginKept READ loginKept NOTIFY changed)

public:
    KoochLanguage(QObject *parent, const KPluginMetaData &data)
        : KQuickConfigModule(parent, data)
    {
        setButtons(NoAdditionalButton);
        m_current = readCurrent();
        m_persian = m_current == QLatin1String("fa");
    }

    QString current() const { return m_current; }
    bool persian() const { return m_persian; }
    bool busy() const { return m_busy; }
    bool done() const { return m_done; }
    bool loginKept() const { return m_loginKept; }

    // fa یا en؛ everywhere یعنی صفحه‌ی ورود و پیام‌های سیستم هم عوض شوند (رمز مدیر می‌خواهد).
    Q_INVOKABLE void choose(const QString &code, bool everywhere)
    {
        if (m_busy || (code != QLatin1String("fa") && code != QLatin1String("en")))
            return;
        m_busy = true;
        m_loginKept = false;
        Q_EMIT changed();
        auto *person = new QProcess(this);
        connect(person, &QProcess::finished, this, [this, person, code, everywhere]() {
            person->deleteLater();
            m_current = code;
            if (!everywhere || systemLanguage() == code) {
                finish();
                return;
            }
            auto *system = new QProcess(this);
            connect(system, &QProcess::finished, this, [this, system](int exitCode) {
                system->deleteLater();
                m_loginKept = exitCode != 0;
                finish();
            });
            system->start(QStringLiteral("pkexec"), {QStringLiteral("/usr/sbin/kooch-language"), code});
        });
        person->start(QStringLiteral("/usr/bin/python3"), {QStringLiteral("/usr/share/kooch/apps/language/main.py"), QStringLiteral("--person"), code});
    }

    Q_INVOKABLE void logout()
    {
        auto message = QDBusMessage::createMethodCall(QStringLiteral("org.kde.Shutdown"), QStringLiteral("/Shutdown"),
                                                      QStringLiteral("org.kde.Shutdown"), QStringLiteral("logout"));
        QDBusConnection::sessionBus().asyncCall(message);
    }

Q_SIGNALS:
    void changed();

private:
    void finish()
    {
        m_busy = false;
        m_done = true;
        Q_EMIT changed();
    }

    static QString readCurrent()
    {
        const QString file = QStandardPaths::writableLocation(QStandardPaths::GenericConfigLocation) + QStringLiteral("/plasma-localerc");
        QString lang = QSettings(file, QSettings::IniFormat).value(QStringLiteral("Translations/LANGUAGE")).toString();
        if (lang.isEmpty())
            lang = qEnvironmentVariable("LANGUAGE", qEnvironmentVariable("LANG"));
        return lang.startsWith(QLatin1String("en")) ? QStringLiteral("en") : QStringLiteral("fa");
    }

    static QString systemLanguage()
    {
        QFile f(QStringLiteral("/etc/default/locale"));
        if (f.open(QIODevice::ReadOnly) && f.readAll().contains("LANG=en"))
            return QStringLiteral("en");
        return QStringLiteral("fa");
    }

    QString m_current;
    bool m_persian = true;
    bool m_busy = false;
    bool m_done = false;
    bool m_loginKept = false;
};

K_PLUGIN_CLASS_WITH_JSON(KoochLanguage, "kcm_kooch_language.json")

#include "language.moc"
