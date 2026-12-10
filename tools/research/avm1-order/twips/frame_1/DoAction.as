var vals = [0.01, 0.024, 0.025, 0.026, 0.049, 0.05, 0.074, 0.075, 0.076, 1.2345, 7.19999, -0.01, -0.024, -0.025, -0.026, -0.049, -0.075, -1.2345, 100.0249, 100.025, 100.0251, 1999.4749, 1999.475];
var out = "";
var i = 0;
while(i < vals.length)
{
   spr._x = vals[i];
   spr._y = vals[i];
   out += " " + vals[i] + "->" + spr._x + "/" + spr._y;
   spr._x = 0;
   spr._x += vals[i];
   out += "(+=" + spr._x + ")";
   i++;
}
trace("TWIP" + out);
var v = 0;
spr._x = 0;
var k = 0;
var acc = "";
while(k < 8)
{
   spr._x += 7.19999;
   acc += " " + spr._x;
   k++;
}
trace("ACC" + acc);
