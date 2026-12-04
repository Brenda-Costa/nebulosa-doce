var Colisor = {
    colidem: function (a, b) {
        return a.x < b.x + b.largura &&
               a.x + a.largura > b.x &&
               a.y < b.y + b.altura &&
               a.y + a.altura > b.y;
    },

    desenharHitbox: function (ctx, r, colidindo) {
        ctx.save();
        ctx.lineWidth = 2;
        ctx.strokeStyle = colidindo ? '#ff3b5c' : '#00e676';
        ctx.fillStyle = colidindo ? 'rgba(255, 59, 92, 0.25)' : 'rgba(0, 230, 118, 0.12)';
        ctx.fillRect(r.x, r.y, r.largura, r.altura);
        ctx.strokeRect(r.x, r.y, r.largura, r.altura);
        ctx.restore();
    }
};
