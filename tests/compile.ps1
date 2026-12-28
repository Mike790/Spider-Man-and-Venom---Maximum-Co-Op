$ErrorActionPreference='Stop'
(Get-Content -Raw lake/snes/cpu.c).Replace('uint8_t opcode = cpu_readOpcode(cpu);','extern void record(Cpu*); record(cpu); uint8_t opcode = cpu_readOpcode(cpu);') | Set-Content cpu_trace.c
$files=(Get-ChildItem lake/snes/*.c | Where-Object Name -ne cpu.c | ForEach-Object {"lake/snes/"+$_.Name}) -join " "
@"
@call "C:\Program Files\Microsoft Visual Studio\18\Community\Common7\Tools\VsDevCmd.bat" -arch=x64 >nul
@cl /nologo /O2 /std:c11 /LD /Ilake/snes probe.c cpu_trace.c $files /Fe:probe.dll 
"@ | Set-Content compile.cmd -Encoding ascii
.\compile.cmd
