{ Sample Program 4: Error Test }
{ Tests: undeclared variable, missing semicolon, type error }

program ErrorTest;
var
    x : integer;
begin
    x := 10;
    y := 20;
    writeln(x)
end.
