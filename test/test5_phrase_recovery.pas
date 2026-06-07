{ Test 5: Phrase-level recovery test }
{ Missing semicolon, extra token, missing type }

program RecoveryTest;
var
    x : integer;
    y : integer
begin
    x := 10
    y := x + 5;
    writeln(y)
end.