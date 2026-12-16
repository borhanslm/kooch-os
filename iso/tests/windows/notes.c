// A small Windows program for testing "Windows Programs". It saves a file where Windows programs save files,
// and tries to read things it must not see on KoochOS. What it found goes into the saved file and the window.
#include <windows.h>
#include <shlobj.h>
#include <stdio.h>
static int can_read(const char *p) { HANDLE h = CreateFileA(p, GENERIC_READ, 7, 0, OPEN_EXISTING, 0, 0); if (h == INVALID_HANDLE_VALUE) return 0; CloseHandle(h); return 1; }
static int can_list(const char *p) { WIN32_FIND_DATAA d; int n = 0; HANDLE h = FindFirstFileA(p, &d); if (h == INVALID_HANDLE_VALUE) return -1; do n++; while (FindNextFileA(h, &d)); FindClose(h); return n; }
int WINAPI WinMain(HINSTANCE a, HINSTANCE b, LPSTR line, int show) {
  char docs[MAX_PATH], path[MAX_PATH], text[2000];
  SHGetFolderPathA(0, CSIDL_PERSONAL, 0, 0, docs);
  sprintf(path, "%s\\kooch-test.txt", docs);
  sprintf(text, "bits=%d\r\nletter readable=%d\r\npictures entries=%d\r\npasswd readable=%d\r\ndocuments=%s\r\n", (int)sizeof(void *) * 8,
    can_read("Z:\\home\\ali\\letter.txt"), can_list("Z:\\home\\ali\\Pictures\\*"), can_read("Z:\\etc\\shadow"), docs);
  FILE *f = fopen(path, "wb"); if (f) { fputs(text, f); fclose(f); }
  MessageBoxA(0, text, f ? "Kooch Test Notes" : "Kooch Test Notes: NOT SAVED", MB_OK);
  return f ? 0 : 1;
}
