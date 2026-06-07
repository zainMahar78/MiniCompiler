{ Sample Program 2: Control Flow }
{ Tests: if-else, while loop, boolean conditions }

program ControlFlow;
var
    n     : integer;
    count : integer;
    total : integer;
begin
    n     := 10;
    count := 1;
    total := 0;
    while count <= n do
    begin
        total := total + count;
        count := count + 1
    end;
    if total > 50 then
        writeln(total)
    else
        writeln(0)
end.
