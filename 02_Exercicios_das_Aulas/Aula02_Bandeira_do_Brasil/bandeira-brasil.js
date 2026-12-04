var canvas = document.getElementById('bandeira');
var ctx = canvas.getContext('2d');

var L = canvas.width;
var A = canvas.height;
var modulo = L / 20;

ctx.fillStyle = '#009c3b';
ctx.fillRect(0, 0, L, A);

var margem = 1.7 * modulo;
ctx.beginPath();
ctx.moveTo(L / 2, margem);
ctx.lineTo(L - margem, A / 2);
ctx.lineTo(L / 2, A - margem);
ctx.lineTo(margem, A / 2);
ctx.closePath();
ctx.fillStyle = '#ffdf00';
ctx.fill();

var raio = 3.5 * modulo;
ctx.beginPath();
ctx.arc(L / 2, A / 2, raio, 0, Math.PI * 2);
ctx.fillStyle = '#002776';
ctx.fill();

ctx.save();
ctx.beginPath();
ctx.arc(L / 2, A / 2, raio, 0, Math.PI * 2);
ctx.clip();
ctx.translate(L / 2, A / 2);
ctx.rotate(-0.12);
ctx.fillStyle = '#ffffff';
ctx.fillRect(-raio, -0.25 * modulo, raio * 2, 0.75 * modulo);

ctx.fillStyle = '#009c3b';
ctx.font = 'bold ' + Math.round(0.5 * modulo) + 'px Arial';
ctx.textAlign = 'center';
ctx.textBaseline = 'middle';
ctx.fillText('ORDEM E PROGRESSO', 0, 0.12 * modulo);
ctx.restore();

ctx.lineWidth = 2;
ctx.strokeStyle = 'rgba(0, 0, 0, 0.25)';
ctx.beginPath();
ctx.arc(L / 2, A / 2, raio, 0, Math.PI * 2);
ctx.stroke();
