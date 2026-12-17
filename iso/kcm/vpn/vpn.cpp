// صفحه‌ی «وی‌پی‌ان» در تنظیمات سیستم: پنجره‌ی وی‌پی‌ان کوچ را باز می‌کند، تا هر کس VPN را در تنظیمات هم پیدا کند.
#include <KPluginFactory>
#include <KQuickConfigModule>
#include <QProcess>
#include <QSettings>
#include <QStandardPaths>

class KoochVpn : public KQuickConfigModule
{
    Q_OBJECT
    Q_PROPERTY(bool persian READ persian CONSTANT)

public:
    KoochVpn(QObject *parent, const KPluginMetaData &data)
        : KQuickConfigModule(parent, data)
    {
        setButtons(NoAdditionalButton);
    }

    // همان زبانی که پلاسما برای این کاربر نگه داشته است؛ اگر نبود، زبان محیط.
    bool persian() const
    {
        const QString file = QStandardPaths::writableLocation(QStandardPaths::GenericConfigLocation) + QStringLiteral("/plasma-localerc");
        QString lang = QSettings(file, QSettings::IniFormat).value(QStringLiteral("Translations/LANGUAGE")).toString();
        if (lang.isEmpty())
            lang = qEnvironmentVariable("LANGUAGE", qEnvironmentVariable("LANG"));
        return !lang.startsWith(QLatin1String("en"));
    }

    Q_INVOKABLE void open()
    {
        QProcess::startDetached(QStringLiteral("/usr/bin/python3"), {QStringLiteral("/usr/share/kooch/apps/vpn/main.py")});
    }

    Q_INVOKABLE void advanced()
    {
        QProcess::startDetached(QStringLiteral("systemsettings"), {QStringLiteral("kcm_networkmanagement")});
    }
};

K_PLUGIN_CLASS_WITH_JSON(KoochVpn, "kcm_kooch_vpn.json")

#include "vpn.moc"
