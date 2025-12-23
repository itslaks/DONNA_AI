/**
 * animation-performance.js
 * Performance monitoring and optimization for animations
 */

class AnimationPerformanceMonitor {
    constructor() {
        this.metrics = {
            totalAnimations: 0,
            activeAnimations: 0,
            fps: 60,
            frameTime: 0,
            droppedFrames: 0,
        };
        this.observers = [];
        this.init();
    }

    init() {
        // Monitor FPS
        this.monitorFPS();
        
        // Monitor animation performance
        this.monitorAnimations();
        
        // Optimize animations based on performance
        this.optimizeAnimations();
        
        // Add performance controls
        this.addPerformanceControls();
    }

    monitorFPS() {
        let lastTime = performance.now();
        let frames = 0;
        let fps = 60;

        const measureFPS = () => {
            frames++;
            const currentTime = performance.now();
            
            if (currentTime >= lastTime + 1000) {
                fps = Math.round((frames * 1000) / (currentTime - lastTime));
                this.metrics.fps = fps;
                frames = 0;
                lastTime = currentTime;
                
                // Log if FPS drops
                if (fps < 30) {
                    console.warn(`⚠️ Low FPS detected: ${fps} fps`);
                    this.optimizeForLowFPS();
                }
            }
            
            requestAnimationFrame(measureFPS);
        };
        
        requestAnimationFrame(measureFPS);
    }

    monitorAnimations() {
        // Count active animations
        const countAnimations = () => {
            const animatedElements = document.querySelectorAll('[style*="animation"], .animate-gpu, [class*="animate-"]');
            this.metrics.activeAnimations = animatedElements.length;
            this.metrics.totalAnimations = animatedElements.length;
        };
        
        const observer = new MutationObserver(() => {
            countAnimations();
        });
        
        observer.observe(document.body, {
            childList: true,
            subtree: true,
            attributes: true,
            attributeFilter: ['class', 'style']
        });
        
        countAnimations();
    }

    optimizeAnimations() {
        // Reduce animations on low-end devices
        if (this.isLowEndDevice()) {
            this.reduceAnimations();
        }
        
        // Respect prefers-reduced-motion
        if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
            this.disableAnimations();
        }
        
        // Monitor and adjust based on performance
        setInterval(() => {
            if (this.metrics.fps < 30 && this.metrics.activeAnimations > 10) {
                this.reduceAnimations();
            } else if (this.metrics.fps > 55 && this.metrics.activeAnimations < 5) {
                this.enableAnimations();
            }
        }, 5000);
    }

    isLowEndDevice() {
        // Check for low-end device indicators
        const hardwareConcurrency = navigator.hardwareConcurrency || 2;
        const deviceMemory = navigator.deviceMemory || 4;
        const connection = navigator.connection;
        
        return (
            hardwareConcurrency < 4 ||
            deviceMemory < 4 ||
            (connection && connection.effectiveType === '2g' || connection.effectiveType === 'slow-2g')
        );
    }

    reduceAnimations() {
        // Reduce animation complexity
        document.documentElement.style.setProperty('--animation-duration', '0.3s');
        document.documentElement.style.setProperty('--animation-timing', 'ease-out');
        
        // Disable heavy animations
        document.querySelectorAll('.glow-pulse-intense, .glow-orb, .liquid-morph').forEach(el => {
            el.style.animation = 'none';
        });
        
        // Reduce particle count
        const particles = document.querySelectorAll('.particle, [class*="particle"]');
        particles.forEach((particle, index) => {
            if (index > 10) {
                particle.style.display = 'none';
            }
        });
        
        console.log('🎨 Animations optimized for performance');
    }

    enableAnimations() {
        // Re-enable animations if performance is good
        document.documentElement.style.setProperty('--animation-duration', '0.6s');
        document.documentElement.style.setProperty('--animation-timing', 'cubic-bezier(0.23, 1, 0.32, 1)');
        
        document.querySelectorAll('.glow-pulse-intense, .glow-orb, .liquid-morph').forEach(el => {
            el.style.animation = '';
        });
    }

    disableAnimations() {
        // Disable all animations for reduced motion
        const style = document.createElement('style');
        style.id = 'reduced-motion-override';
        style.textContent = `
            *, *::before, *::after {
                animation-duration: 0.01ms !important;
                animation-iteration-count: 1 !important;
                transition-duration: 0.01ms !important;
            }
        `;
        document.head.appendChild(style);
    }

    optimizeForLowFPS() {
        // Temporarily reduce animations
        this.reduceAnimations();
        
        // Schedule re-enable after performance improves
        setTimeout(() => {
            if (this.metrics.fps > 50) {
                this.enableAnimations();
            }
        }, 10000);
    }

    addPerformanceControls() {
        // Add performance panel (hidden by default, accessible via console)
        const panel = document.createElement('div');
        panel.id = 'performance-panel';
        panel.style.cssText = `
            position: fixed;
            top: 10px;
            right: 10px;
            background: rgba(0, 0, 0, 0.8);
            color: #00ff88;
            padding: 15px;
            border-radius: 8px;
            font-family: 'JetBrains Mono', monospace;
            font-size: 12px;
            z-index: 10000;
            display: none;
            min-width: 200px;
        `;
        
        const updatePanel = () => {
            panel.innerHTML = `
                <div style="margin-bottom: 10px; font-weight: bold; color: var(--orange-primary);">
                    Performance Monitor
                </div>
                <div>FPS: <span style="color: ${this.metrics.fps > 50 ? '#00ff88' : this.metrics.fps > 30 ? '#ffaa00' : '#ff4444'}">${this.metrics.fps}</span></div>
                <div>Active Animations: ${this.metrics.activeAnimations}</div>
                <div>Dropped Frames: ${this.metrics.droppedFrames}</div>
                <div style="margin-top: 10px; padding-top: 10px; border-top: 1px solid rgba(255,255,255,0.1);">
                    <button id="toggle-optimization" style="
                        background: var(--orange-primary);
                        border: none;
                        padding: 5px 10px;
                        border-radius: 4px;
                        color: white;
                        cursor: pointer;
                        font-size: 11px;
                        width: 100%;
                    ">Toggle Optimization</button>
                </div>
            `;
            
            panel.querySelector('#toggle-optimization').addEventListener('click', () => {
                if (this.metrics.fps < 30) {
                    this.enableAnimations();
                } else {
                    this.reduceAnimations();
                }
            });
        };
        
        setInterval(updatePanel, 1000);
        document.body.appendChild(panel);
        
        // Toggle with Ctrl+Shift+P
        document.addEventListener('keydown', (e) => {
            if ((e.ctrlKey || e.metaKey) && e.shiftKey && e.key === 'P') {
                panel.style.display = panel.style.display === 'none' ? 'block' : 'none';
            }
        });
        
        // Expose to window for debugging
        window.performanceMonitor = this;
        window.showPerformancePanel = () => {
            panel.style.display = 'block';
        };
    }

    getMetrics() {
        return { ...this.metrics };
    }

    // Public API for manual optimization
    setAnimationQuality(quality) {
        // quality: 'high' | 'medium' | 'low' | 'off'
        switch (quality) {
            case 'high':
                this.enableAnimations();
                break;
            case 'medium':
                this.reduceAnimations();
                break;
            case 'low':
                this.reduceAnimations();
                document.querySelectorAll('[class*="animate-"]').forEach(el => {
                    el.style.animationDuration = '0.2s';
                });
                break;
            case 'off':
                this.disableAnimations();
                break;
        }
    }
}

// Initialize performance monitor
if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', () => {
        window.animationPerformanceMonitor = new AnimationPerformanceMonitor();
    });
} else {
    window.animationPerformanceMonitor = new AnimationPerformanceMonitor();
}

export default AnimationPerformanceMonitor;

