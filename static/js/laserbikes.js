window.laserbikes ??= {};

window.laserbikes = {
    state: null,
    bikeId: null,
    stream: null,

    init() {
        const canvas = document.getElementById("game");
        if (!canvas) return;
        this.canvas = canvas;
        this.ctx = canvas.getContext("2d");

        document.getElementById("join-button")?.addEventListener("click", () => this.join());
        document.getElementById("callsign")?.addEventListener("keydown", event => {
            if (event.key === "Enter") this.join();
        });
        document.getElementById("reset-button")?.addEventListener("click", () => {
            if (this.bikeId) fetch(`/reset`, {method: "POST"});
        });

        window.addEventListener("keydown", event => {
            const map = {ArrowUp: "up", w: "up", W: "up", ArrowDown: "down", s: "down", S: "down", ArrowLeft: "left", a: "left", A: "left", ArrowRight: "right", d: "right", D: "right"};
            const direction = map[event.key];
            if (direction) {
                event.preventState?.();
                event.preventDefault();
                this.turn(direction);
            }
        });

        document.querySelectorAll("[data-direction]").forEach(button => {
            button.addEventListener("pointerdown", event => {
                event.preventDefault();
                this.turn(button.dataset.direction);
            });
        });

        this.drawEmpty();
        const saved = sessionStorage.getItem("laserbikes.callsign") || "";
        const input = document.getElementById("callsign");
        if (input) input.value = saved;
    },

    async join() {
        const input = document.getElementById("callsign");
        const name = (input?.value || "ROOKIE").trim().slice(0, 18);
        sessionStorage.setItem("laserbikes.callsign", name);
        this.bikeId ||= crypto.randomUUID().replaceAll("-", "");

        const params = new URLSearchParams({bike: this.bikeId, name: name || "ROOKIE"});
        const response = await fetch(`/join?${params}`, {method: "POST"});
        if (!response.ok) return;

        document.getElementById("join-overlay")?.classList.add("hidden");
        this.openStream();
    },

    openStream() {
        this.stream?.close();
        this.stream = new EventSource(`/live?bike=${encodeURIComponent(this.bikeId)}`);
        this.stream.onerror = () => {
            document.getElementById("status")?.classList.add("offline");
        };
    },

    turn(direction) {
        if (!this.bikeId) return;
        const params = new URLSearchParams({bike: this.bikeId, dir: direction});
        fetch(`/turn?${params}`, {method: "POST", keepalive: true});
    },

    update(state) {
        this.state = state;
        document.getElementById("status")?.classList.remove("offline");
        document.getElementById("round").textContent = `ROUND ${state.round}`;
        this.renderScoreboard(state);
        this.draw(state);
    },

    renderScoreboard(state) {
        const board = document.getElementById("scoreboard");
        if (!board) return;
        board.innerHTML = state.players.map((player, index) => {
            const you = player.id === state.you ? " is-you" : "";
            const dead = player.alive ? "" : " is-crashed";
            return `<div class="rider${you}${dead}">
                <span class="rank">${String(index + 1).padStart(2, "0")}</span>
                <span class="rider-dot" style="--rider:${player.color}"></span>
                <span class="rider-name">${this.escape(player.name)}</span>
                <strong>${player.score}</strong>
            </div>`;
        }).join("");
    },

    escape(value) {
        const node = document.createElement("span");
        node.textContent = value;
        return node.innerHTML;
    },

    drawEmpty() {
        this.draw({cols: 80, rows: 50, trails: [], players: []});
    },

    draw(state) {
        if (!this.ctx) return;
        const ctx = this.ctx;
        const canvas = this.canvas;
        const cw = canvas.width;
        const ch = canvas.height;
        const cellW = cw / state.cols;
        const cellH = ch / state.rows;

        ctx.fillStyle = "#070a0d";
        ctx.fillRect(0, 0, cw, ch);

        ctx.strokeStyle = "rgba(112, 222, 232, 0.055)";
        ctx.lineWidth = 1;
        ctx.beginPath();
        for (let x = 0; x <= state.cols; x++) {
            const px = Math.round(x * cellW) + 0.5;
            ctx.moveTo(px, 0);
            ctx.lineTo(px, ch);
        }
        for (let y = 0; y <= state.rows; y++) {
            const py = Math.round(y * cellH) + 0.5;
            ctx.moveTo(0, py);
            ctx.lineTo(cw, py);
        }
        ctx.stroke();

        const colors = {};
        for (const player of state.players) colors[player.id] = player.color;

        ctx.shadowBlur = 8;
        for (const trail of state.trails) {
            ctx.fillStyle = colors[trail.owner] || "#ffffff";
            ctx.shadowColor = ctx.fillStyle;
            ctx.fillRect(trail.x * cellW + 1, trail.y * cellH + 1, Math.max(1, cellW - 2), Math.max(1, cellH - 2));
        }

        ctx.shadowBlur = 16;
        for (const bike of state.players) {
            if (!bike.alive) continue;
            ctx.fillStyle = bike.color;
            ctx.shadowColor = bike.color;
            ctx.fillRect(bike.x * cellW - 1, bike.y * cellH - 1, cellW + 2, cellH + 2);

            ctx.fillStyle = "#ffffff";
            ctx.shadowBlur = 4;
            const cx = (bike.x + 0.5) * cellW;
            const cy = (bike.y + 0.5) * cellH;
            ctx.beginPath();
            ctx.arc(cx, cy, Math.max(1.5, cellW * 0.16), 0, Math.PI * 2);
            ctx.fill();
        }
        ctx.shadowBlur = 0;

        ctx.strokeStyle = "rgba(94, 231, 255, 0.34)";
        ctx.strokeRect(0.5, 0.5, cw - 1, ch - 1);
    }
};

window.laserbikes.init();
