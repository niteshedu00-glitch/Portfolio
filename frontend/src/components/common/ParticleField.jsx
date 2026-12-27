import { useEffect, useRef } from "react";

const colors = ["#9a82ff", "#72e7f2", "#f3a5cc", "#a9a0ff"];

export default function ParticleField() {
  const canvasRef = useRef(null);

  useEffect(() => {
    const canvas = canvasRef.current;
    const context = canvas.getContext("2d");
    const reducedMotion = window.matchMedia(
      "(prefers-reduced-motion: reduce)",
    ).matches;
    let frame;
    let particles = [];
    let width = 0;
    let height = 0;

    const resize = () => {
      const ratio = Math.min(window.devicePixelRatio || 1, 2);
      width = window.innerWidth;
      height = window.innerHeight;
      canvas.width = width * ratio;
      canvas.height = height * ratio;
      context.setTransform(ratio, 0, 0, ratio, 0, 0);
      particles = Array.from({ length: Math.min(110, Math.floor(width / 10)) }, () => ({
        x: Math.random() * width,
        y: Math.random() * height,
        radius: Math.random() * 1.7 + 0.4,
        speed: Math.random() * 0.17 + 0.04,
        alpha: Math.random() * 0.55 + 0.18,
        color: colors[Math.floor(Math.random() * colors.length)],
        phase: Math.random() * Math.PI * 2,
      }));
      if (reducedMotion) draw(0);
    };

    const draw = (time) => {
      context.clearRect(0, 0, width, height);
      particles.forEach((particle) => {
        const drift = reducedMotion ? 0 : Math.sin(time * 0.0004 + particle.phase) * 7;
        context.beginPath();
        context.fillStyle = particle.color;
        context.globalAlpha = particle.alpha;
        context.arc(
          particle.x + drift,
          (particle.y - (reducedMotion ? 0 : time * particle.speed * 0.025) + height) %
            height,
          particle.radius,
          0,
          Math.PI * 2,
        );
        context.fill();
      });
      context.globalAlpha = 1;
      if (!reducedMotion) frame = requestAnimationFrame(draw);
    };

    resize();
    if (!reducedMotion) frame = requestAnimationFrame(draw);
    window.addEventListener("resize", resize);
    return () => {
      cancelAnimationFrame(frame);
      window.removeEventListener("resize", resize);
    };
  }, []);

  return <canvas aria-hidden="true" className="particle-field" ref={canvasRef} />;
}
