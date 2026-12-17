# صفحه‌ی «زبان کوچ» در تنظیمات سیستم: فارسی یا انگلیسی برای همه‌جای کامپیوتر.
# با build.sh کنار همین فایل ساخته می‌شود؛ فایل .so ساخته‌شده در includes.chroot_after_packages گذاشته می‌شود.
cmake_minimum_required(VERSION 3.20)
project(kcm_kooch_language)

set(QT_MAJOR_VERSION 6)
find_package(ECM 6.0 REQUIRED NO_MODULE)
set(CMAKE_MODULE_PATH ${ECM_MODULE_PATH})
include(KDEInstallDirs6)
include(KDECMakeSettings)
include(KDECompilerSettings NO_POLICY_SCOPE)

find_package(Qt6 REQUIRED COMPONENTS Core Quick DBus)
find_package(KF6 REQUIRED COMPONENTS KCMUtils CoreAddons)

kcmutils_add_qml_kcm(kcm_kooch_language SOURCES language.cpp)
target_link_libraries(kcm_kooch_language PRIVATE Qt6::Quick Qt6::DBus KF6::KCMUtilsQuick KF6::CoreAddons)
