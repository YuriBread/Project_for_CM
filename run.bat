@echo off
REM Установка кодировки UTF-8 для корректного вывода кириллицы в консоли Windows
chcp 65001 > nul

REM Если передан путь к конфигурации как аргумент, используем его, иначе config.ini по умолчанию
if "%~1"=="" (
    set CONFIG_PATH=config.ini
) else (
    set CONFIG_PATH=%~1
)

REM Запуск основного скрипта анализатора зависимостей
python src\main.py "%CONFIG_PATH%"

REM Проверка кода возврата (если произошла ошибка, выводим предупреждение)
if %ERRORLEVEL% neq 0 (
    echo Программа завершилась с ошибкой. Код выхода: %ERRORLEVEL%
    exit /b %ERRORLEVEL%
)
