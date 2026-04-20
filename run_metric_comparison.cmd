@echo off

REM python inputoutput.py 0 7 scenario1 < data\cases\handmade_casC2.txt
REM python inputoutput.py 0 7 scenario2 < data\cases\handmade_casC4.txt
REM goto end

echo "start"
python inputoutput.py 0 6 cas2 < data\cases\handmade_casC2.txt
echo "end CasC2"
python inputoutput.py 0 6 cas4 < data\cases\handmade_casC4.txt
echo "end casC4"
python inputoutput.py 0 6 sioux_base < data\cases\sioux_base.txt
echo "end sioux_base"
python inputoutput.py 0 6 quiondo_base < data\cases\quiondo_case.txt
echo "end quiondo"

:end
echo on