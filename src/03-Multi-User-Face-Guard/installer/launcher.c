#define UNICODE
#define _UNICODE
#include <windows.h>
#include <wchar.h>

/* Use only absolute, quoted paths. The private runtime never modifies system Python. */
int WINAPI wWinMain(HINSTANCE instance,HINSTANCE previous,PWSTR arguments,int show) {
    wchar_t home[32768], python[32768], script[32768], command[32768];
    if(!GetModuleFileNameW(NULL,home,32768)) return 1;
    wchar_t *slash=wcsrchr(home,L'\\'); if(!slash)return 1; *slash=0;
    const wchar_t *entry=L"startup.py";
    BOOL wait=FALSE;
    if(wcscmp(arguments,L"--healthcheck")==0){entry=L"healthcheck.py";wait=TRUE;}
    else if(wcscmp(arguments,L"--maintenance")==0){entry=L"maintenance.py";wait=TRUE;}
    else if(*arguments && wcscmp(arguments,L"--background")!=0 && wcscmp(arguments,L"--handoff")!=0){
        MessageBoxW(NULL,L"Unknown application option.",L"LaptopScreenGuard",MB_ICONERROR);return 2;
    }
    if(swprintf(python,32768,L"%ls\\runtime\\pythonw.exe",home)<0 ||
       swprintf(script,32768,L"%ls\\app\\%ls",home,entry)<0 ||
       swprintf(command,32768,L"\"%ls\" \"%ls\"%ls",python,script,
                wcscmp(arguments,L"--background")==0 ? L" --background" : (wcscmp(arguments,L"--handoff")==0 ? L" --handoff" : L""))<0) return 1;
    STARTUPINFOW si={0}; PROCESS_INFORMATION pi={0}; si.cb=sizeof(si);
    if(!CreateProcessW(python,command,NULL,NULL,FALSE,CREATE_NO_WINDOW,NULL,home,&si,&pi)){
        MessageBoxW(NULL,L"The bundled runtime could not start. Run Setup again to repair this app.",L"LaptopScreenGuard",MB_ICONERROR);return 1;
    }
    CloseHandle(pi.hThread);
    DWORD result=0;
    if(wait){WaitForSingleObject(pi.hProcess,INFINITE);GetExitCodeProcess(pi.hProcess,&result);}
    CloseHandle(pi.hProcess);
    return (int)result;
}
