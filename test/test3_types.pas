{ Sample Program 3: Multiple Types }
{ Tests: integer, real, boolean, multiple declarations }

program MultiType;
var
    age    : integer;
    height : real;
    pass   : boolean;
begin
    age    := 20;
    height := 5;
    pass   := true;
    if pass = true then
        writeln(age)
    else
        writeln(0)
end.
