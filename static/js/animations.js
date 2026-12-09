document.addEventListener("DOMContentLoaded", () => {
    const prefersReducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    if (prefersReducedMotion) return;

    if (typeof gsap !== "undefined") {
        gsap.registerPlugin(ScrollTrigger);

        gsap.from(".fade-up", {
            y: 28,
            opacity: 0,
            duration: 0.75,
            stagger: 0.12,
            ease: "power3.out",
        });

        document.querySelectorAll(".reveal").forEach((el) => {
            gsap.from(el, {
                scrollTrigger: { trigger: el, start: "top 88%" },
                y: 24,
                opacity: 0,
                duration: 0.65,
                ease: "power2.out",
            });
        });
    }

    const canvas = document.getElementById("particles-canvas");
    if (!canvas) return;
    const ctx = canvas.getContext("2d");
    let width = (canvas.width = window.innerWidth);
    let height = (canvas.height = window.innerHeight);

    window.addEventListener("resize", () => {
        width = canvas.width = window.innerWidth;
        height = canvas.height = window.innerHeight;
    });

    const particles = Array.from({ length: 36 }, () => ({
        x: Math.random() * width,
        y: Math.random() * height,
        r: Math.random() * 2 + 0.8,
        dx: (Math.random() - 0.5) * 0.35,
        dy: (Math.random() - 0.5) * 0.35,
        color: Math.random() > 0.5 ? "rgba(254, 44, 85, 0.35)" : "rgba(37, 244, 238, 0.35)",
    }));

    function animate() {
        ctx.clearRect(0, 0, width, height);
        for (const p of particles) {
            p.x = (p.x + p.dx + width) % width;
            p.y = (p.y + p.dy + height) % height;
            ctx.beginPath();
            ctx.arc(p.x, p.y, p.r, 0, Math.PI * 2);
            ctx.fillStyle = p.color;
            ctx.fill();
        }
        requestAnimationFrame(animate);
    }
    animate();
});