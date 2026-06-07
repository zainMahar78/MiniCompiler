{ Sample Program 1: Basic Variables and Arithmetic }
{ Tests: declarations, assignment, writeln }

program BasicMath;
var
    x : integer;
    y : integer;
    result : integer;
begin
    x := 10;
    y := 5;
    result := x + y * 2;
    writeln(result)
end.
