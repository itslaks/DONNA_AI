/* particles.js */

export function initParticles() {
  const bg = document.querySelector('.cyberpunk-bg');
  if (!bg) return;
  
  for (let i = 0; i < 15; i++) {
    const particle = document.createElement('div');
    particle.className = 'particle';
    particle.style.left = `${Math.random() * 100}%`;
    particle.style.animationDelay = `${Math.random() * 15}s`;
    particle.style.animationDuration = `${15 + Math.random() * 10}s`;
    bg.appendChild(particle);
  }
}