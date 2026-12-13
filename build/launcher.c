// iPhoneCast · GPL-3.0 · Windows x64, no administrator privileges required.
#define _UNICODE
#include <windows.h>
#include <shlobj.h>
#include <wchar.h>
#include <stdio.h>

static int alert(const wchar_t *text) {
    MessageBoxW(NULL, text, L"iPhoneCast", MB_ICONINFORMATION);
    return 1;
}

int WINAPI wWinMain(HINSTANCE module, HINSTANCE previous, PWSTR args, int show) {
    HANDLE guard = CreateMutexW(NULL, FALSE, L"Local\\iPhoneCast-v1");
    if (!guard || GetLastError() == ERROR_ALREADY_EXISTS)
        return alert(L"iPhoneCast已在运行，请用 Alt + Tab 切换窗口。");
    wchar_t dir[1024], work[1024], bundle[1100], cmd[4096], exe[1300];
    DWORD size = GetModuleFileNameW(NULL, dir, 1024);
    if (!size || size >= 1024 || !wcsrchr(dir, L'\\')) return alert(L"请将程序放到较短的路径。");
    *wcsrchr(dir, L'\\') = 0;
    swprintf(exe, 1300, L"%ls\\runtime\\pythonw.exe", dir);
    #ifdef PORTABLE
    BOOL offline = TRUE;
#else
    BOOL offline = FALSE;
#endif
    if (offline) {
        swprintf(cmd, 4096, L"\"%ls\" -B \"%ls\\app\\__main__.py\"", exe, dir);
        wcscpy(work, dir);
    } else {
        if (SHGetFolderPathW(NULL, CSIDL_LOCAL_APPDATA, NULL, 0, work) != S_OK)
            return alert(L"无法访问本机应用目录。");
        wcscat(work, L"\\iPhoneCast");
        if (!CreateDirectoryW(work, NULL) && GetLastError() != ERROR_ALREADY_EXISTS)
            return alert(L"无法创建iPhoneCast目录。");
        swprintf(bundle, 1100, L"%ls\\cast.pyz", work);
        HRSRC r = FindResourceW(module, MAKEINTRESOURCEW(101), RT_RCDATA);
        if (!r) return alert(L"程序资源损坏，请重新下载。");
        DWORD n = SizeofResource(module, r), written = 0;
        void *data = LockResource(LoadResource(module, r));
        HANDLE f = CreateFileW(bundle, GENERIC_WRITE, 0, NULL, CREATE_ALWAYS, FILE_ATTRIBUTE_NORMAL, NULL);
        if (f == INVALID_HANDLE_VALUE) return alert(L"程序文件被占用，请关闭旧窗口。");
        BOOL ok = data && WriteFile(f, data, n, &written, NULL);
        CloseHandle(f);
        if (!ok || written != n) return alert(L"写入应用目录失败。");

        // Use the registered launcher location, never a py.exe from the download directory.
        GetWindowsDirectoryW(exe, MAX_PATH);
        wcscat(exe, L"\\py.exe");
        if (GetFileAttributesW(exe) == INVALID_FILE_ATTRIBUTES) {
            if (SHGetFolderPathW(NULL, CSIDL_LOCAL_APPDATA, NULL, 0, exe) != S_OK) return 1;
            wcscat(exe, L"\\Programs\\Python\\Launcher\\py.exe");
        }
        swprintf(cmd, 4096, L"\"%ls\" -3.12 -I -B \"%ls\"", exe, bundle);
    }
    STARTUPINFOW si = {0};
    PROCESS_INFORMATION pi = {0};
    si.cb = sizeof(si);
    if (!CreateProcessW(exe, cmd, NULL, NULL, FALSE, 0, NULL, work, &si, &pi))
        return alert(offline ? L"无法启动iPhoneCast。请确认已全部解压，并保留同目录的 runtime 和 app 文件夹。如出现安全告警，请停止使用。" : L"无法启动。请确认已安装 Python 3.12 和 py 启动器，或使用离线包。");
    CloseHandle(pi.hThread);
    WaitForSingleObject(pi.hProcess, INFINITE);
    DWORD result;
    GetExitCodeProcess(pi.hProcess, &result);
    CloseHandle(pi.hProcess);
    CloseHandle(guard);
    if (result) return alert(offline ? L"iPhoneCast已停止。请检查是否为 Windows 64 位、文件是否齐全。如出现安全告警，请停止使用。" : L"程序已停止。请检查系统是否为 64 位 Windows，或改用离线包。");
    return 0;
}
