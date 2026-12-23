# Lanza el juego en modo sin servidores y con la partida guardada. Uso: doble clic en Jugar.cmd
$r=(Resolve-Path "$PSScriptRoot\..").Path;Set-Location $r
$s="$r\xenia\cache\The Crew\1.gameSave";$c=@('offline','exito','mision','recompensas','respuestas','compra')
if(Test-Path $s){$c+='cargar';New-Item -ItemType Directory -Force "$r\copias"|Out-Null;Copy-Item $s "$r\copias\1.gameSave.$(Get-Date -f yyyyMMdd-HHmmss)"
 Get-ChildItem "$r\copias" -Filter 1.gameSave.*|Sort-Object Name -Descending|Select-Object -Skip 10|Remove-Item}
python herramientas\parches.py 687909AFEA2A0C75 @c
if($LASTEXITCODE){"No se pudo preparar el parche";Read-Host;exit 1}
@"
The Crew sin servidores ($($c -join ' '))

 1. Si Xenia pregunta por la guia, responde No.
 2. En "Press any button" pulsa X (Start). Si sale la ventana del perfil, elige Piloto y vuelve a pulsar X.
 3. En el menu, CONTINUE con Espacio (boton A).
 4. Carga lenta: entre 1 y 2 minutos.

 Mando de Xbox: funciona sin configurar nada.
 Teclado:  E acelerar   Q frenar   A / D girar   Flechas camara
           Espacio = boton A   B = boton B   L = boton X   P = boton Y
           X = Start   Z = Back   Si no responde, manten la tecla un segundo.
"@
Start-Process "$r\xenia\xenia_canary.exe" -WorkingDirectory "$r\xenia" -ArgumentList "`"$r\juego\The Crew (Disc 2).iso`""
