/**
 * ui-enhancements.js
 * Premium UI enhancements and animations
 */

class UIEnhancer {
    constructor() {
        this.init();
    }

    init() {
        // Add entrance animations to elements
        this.addEntranceAnimations();
        
        // Enhance buttons with magnetic effect
        this.enhanceButtons();
        
        // Add hover effects to cards
        this.enhanceCards();
        
        // Add loading animations
        this.enhanceLoadingStates();
        
        // Add scroll animations
        this.initScrollAnimations();
        
        // Add particle effects
        this.initParticleEffects();
    }

    addEntranceAnimations() {
        // Animate main sections on load
        const sections = document.querySelectorAll('[data-view-panel]');
        sections.forEach((section, index) => {
            section.style.opacity = '0';
            section.style.transform = 'translateY(30px)';
            setTimeout(() => {
                section.style.transition = 'all 0.6s cubic-bezier(0.23, 1, 0.32, 1)';
                section.style.opacity = '1';
                section.style.transform = 'translateY(0)';
            }, index * 100);
        });

        // Animate cards with stagger
        const cards = document.querySelectorAll('.card, .glass-panel');
        cards.forEach((card, index) => {
            card.classList.add('animate-gpu');
            setTimeout(() => {
                card.classList.add('animate-slide-blur-bottom');
            }, index * 50);
        });
    }

    enhanceButtons() {
        const buttons = document.querySelectorAll('button, .button, .primary-button, .secondary-button');
        
        buttons.forEach(button => {
            // Add magnetic hover effect
            button.classList.add('magnetic-hover');
            
            // Add ripple effect
            button.addEventListener('click', (e) => {
                this.createRipple(e, button);
            });
            
            // Add glow on hover
            button.addEventListener('mouseenter', () => {
                button.classList.add('glow-pulse-intense');
            });
            
            button.addEventListener('mouseleave', () => {
                button.classList.remove('glow-pulse-intense');
            });
        });
    }

    createRipple(event, element) {
        const ripple = document.createElement('span');
        const rect = element.getBoundingClientRect();
        const size = Math.max(rect.width, rect.height);
        const x = event.clientX - rect.left - size / 2;
        const y = event.clientY - rect.top - size / 2;
        
        ripple.style.cssText = `
            position: absolute;
            width: ${size}px;
            height: ${size}px;
            left: ${x}px;
            top: ${y}px;
            border-radius: 50%;
            background: rgba(255, 107, 53, 0.3);
            transform: scale(0);
            animation: ripple 0.6s ease-out;
            pointer-events: none;
        `;
        
        element.style.position = 'relative';
        element.style.overflow = 'hidden';
        element.appendChild(ripple);
        
        setTimeout(() => ripple.remove(), 600);
    }

    enhanceCards() {
        const cards = document.querySelectorAll('.card, .glass-panel, [data-card]');
        
        cards.forEach(card => {
            // Add 3D tilt effect
            card.addEventListener('mousemove', (e) => {
                const rect = card.getBoundingClientRect();
                const x = e.clientX - rect.left;
                const y = e.clientY - rect.top;
                const centerX = rect.width / 2;
                const centerY = rect.height / 2;
                const rotateX = (y - centerY) / 10;
                const rotateY = (centerX - x) / 10;
                
                card.style.transform = `perspective(1000px) rotateX(${rotateX}deg) rotateY(${rotateY}deg) scale3d(1.02, 1.02, 1.02)`;
            });
            
            card.addEventListener('mouseleave', () => {
                card.style.transform = 'perspective(1000px) rotateX(0) rotateY(0) scale3d(1, 1, 1)';
            });
            
            // Add border glow on hover
            card.addEventListener('mouseenter', () => {
                card.style.transition = 'all 0.3s ease';
                card.style.borderColor = 'rgba(255, 107, 53, 0.5)';
                card.style.boxShadow = '0 0 30px rgba(255, 107, 53, 0.3)';
            });
            
            card.addEventListener('mouseleave', () => {
                card.style.borderColor = '';
                card.style.boxShadow = '';
            });
        });
    }

    enhanceLoadingStates() {
        // Enhance progress bars
        const progressBars = document.querySelectorAll('.progress-bar, .status-progress-fill');
        progressBars.forEach(bar => {
            bar.classList.add('animate-gpu');
            bar.style.transition = 'width 0.4s cubic-bezier(0.23, 1, 0.32, 1)';
        });

        // Add shimmer to loading skeletons
        const skeletons = document.querySelectorAll('.skeleton, [data-skeleton]');
        skeletons.forEach(skeleton => {
            skeleton.style.background = 'linear-gradient(90deg, rgba(255,255,255,0.05) 25%, rgba(255,255,255,0.1) 50%, rgba(255,255,255,0.05) 75%)';
            skeleton.style.backgroundSize = '200% 100%';
            skeleton.style.animation = 'shimmer-advanced 1.5s infinite';
        });
    }

    initScrollAnimations() {
        const observerOptions = {
            threshold: 0.1,
            rootMargin: '0px 0px -50px 0px'
        };

        const observer = new IntersectionObserver((entries) => {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    entry.target.classList.add('animate-slide-blur-bottom');
                    observer.unobserve(entry.target);
                }
            });
        }, observerOptions);

        // Observe all cards and sections
        document.querySelectorAll('.card, .glass-panel, section, [data-animate-on-scroll]').forEach(el => {
            observer.observe(el);
        });
    }

    initParticleEffects() {
        // Add floating particles to background
        const particleContainer = document.createElement('div');
        particleContainer.className = 'particle-container';
        particleContainer.style.cssText = `
            position: fixed;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            pointer-events: none;
            z-index: 0;
            overflow: hidden;
        `;
        document.body.appendChild(particleContainer);

        // Create particles
        for (let i = 0; i < 20; i++) {
            const particle = document.createElement('div');
            particle.style.cssText = `
                position: absolute;
                width: 2px;
                height: 2px;
                background: rgba(255, 107, 53, 0.5);
                border-radius: 50%;
                box-shadow: 0 0 10px rgba(255, 107, 53, 0.8);
                animation: particle-float-up ${15 + Math.random() * 10}s linear infinite;
                left: ${Math.random() * 100}%;
                animation-delay: ${Math.random() * 5}s;
            `;
            particleContainer.appendChild(particle);
        }
    }

    // Add success animation
    showSuccessAnimation(element) {
        element.classList.add('animate-scale-in');
        element.style.animation = 'bounce-in 0.6s cubic-bezier(0.68, -0.55, 0.265, 1.55)';
        setTimeout(() => {
            element.style.animation = '';
        }, 600);
    }

    // Add error shake animation
    showErrorAnimation(element) {
        element.style.animation = 'shake 0.5s ease-in-out';
        setTimeout(() => {
            element.style.animation = '';
        }, 500);
    }

    // Add pulse animation
    addPulse(element) {
        element.classList.add('heartbeat');
    }

    removePulse(element) {
        element.classList.remove('heartbeat');
    }
}

// Initialize UI enhancer when DOM is ready
if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', () => {
        window.uiEnhancer = new UIEnhancer();
    });
} else {
    window.uiEnhancer = new UIEnhancer();
}

export default UIEnhancer;

