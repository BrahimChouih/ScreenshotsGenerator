/**
 * Predefined Canva-style Elements, Online Iconify Search & Custom SVG Library
 * Provides:
 *  - Built-in offline vector shapes (Flashes, Arrows, Shapes, Badges, Decor)
 *  - Online search & SVG fetch via Iconify API (200,000+ open-source vector icons/shapes)
 *  - Safe SVG sanitization, recoloring, and HTMLImageElement caching for Canvas rendering
 */

const ELEMENT_CATEGORIES = [
    { id: 'all', label: 'All' },
    { id: 'flashes', label: 'Flashes' },
    { id: 'arrows', label: 'Arrows' },
    { id: 'shapes', label: 'Shapes' },
    { id: 'badges', label: 'Badges' },
    { id: 'decorative', label: 'Decor' }
];

const ONLINE_SUGGESTED_QUERIES = [
    'flash', 'sparkle', 'arrow', 'star', 'crown',
    'fire', 'rocket', 'badge', 'check', 'heart', 'trophy', 'confetti'
];

const ELEMENT_SWATCH_COLORS = [
    '#FFFFFF', '#000000', '#FFD60A', '#FF9500', '#FF3B30',
    '#FF2D55', '#AF52DE', '#007AFF', '#32ADE6', '#34C759'
];

const ELEMENTS_LIBRARY = [
    // ================= FLASHES & SPARKLES =================
    {
        id: 'lightning-flash',
        name: 'Lightning Flash',
        category: 'flashes',
        keywords: ['flash', 'bolt', 'lightning', 'energy', 'fast', 'power', 'zap'],
        viewBox: '0 0 100 100',
        defaultColor: '#FFD60A',
        defaultScale: 22,
        renderSvg: (fill, stroke, sw) =>
            `<polygon points="56,8 22,54 46,54 38,92 78,44 54,44" fill="${fill}" stroke="${stroke}" stroke-width="${sw}" stroke-linejoin="round"/>`
    },
    {
        id: 'double-flash',
        name: 'Double Flash',
        category: 'flashes',
        keywords: ['flash', 'bolt', 'lightning', 'double', 'fast'],
        viewBox: '0 0 100 100',
        defaultColor: '#FFD60A',
        defaultScale: 24,
        renderSvg: (fill, stroke, sw) =>
            `<polygon points="44,10 18,50 36,50 28,82 58,42 40,42" fill="${fill}" stroke="${stroke}" stroke-width="${sw}" stroke-linejoin="round"/>
             <polygon points="74,24 56,52 68,52 62,78 86,46 72,46" fill="${fill}" stroke="${stroke}" stroke-width="${sw}" stroke-linejoin="round" opacity="0.85"/>`
    },
    {
        id: 'sparkle-4pt',
        name: '4-Point Sparkle',
        category: 'flashes',
        keywords: ['sparkle', 'star', 'flash', 'shine', 'ai', 'magic', 'glitter'],
        viewBox: '0 0 100 100',
        defaultColor: '#FFFFFF',
        defaultScale: 20,
        renderSvg: (fill, stroke, sw) =>
            `<path d="M50 8 C52 36 64 48 92 50 C64 52 52 64 50 92 C48 64 36 52 8 50 C36 48 48 36 50 8 Z" fill="${fill}" stroke="${stroke}" stroke-width="${sw}" stroke-linejoin="round"/>`
    },
    {
        id: 'sparkle-cluster',
        name: 'Sparkle Cluster',
        category: 'flashes',
        keywords: ['sparkle', 'ai', 'magic', 'stars', 'flash', 'shine'],
        viewBox: '0 0 100 100',
        defaultColor: '#FFD60A',
        defaultScale: 24,
        renderSvg: (fill, stroke, sw) =>
            `<path d="M42 12 C44 32 52 40 72 42 C52 44 44 52 42 72 C40 52 32 44 12 42 C32 40 40 32 42 12 Z" fill="${fill}" stroke="${stroke}" stroke-width="${sw}" stroke-linejoin="round"/>
             <path d="M76 58 C77 67 81 71 90 72 C81 73 77 77 76 86 C75 77 71 73 62 72 C71 71 75 67 76 58 Z" fill="${fill}" stroke="${stroke}" stroke-width="${sw}" stroke-linejoin="round"/>
             <path d="M76 16 C77 22 79 24 85 25 C79 26 77 28 76 34 C75 28 73 26 67 25 C73 24 75 22 76 16 Z" fill="${fill}" stroke="${stroke}" stroke-width="${sw}" stroke-linejoin="round"/>`
    },
    {
        id: 'starburst-badge',
        name: 'Starburst',
        category: 'flashes',
        keywords: ['burst', 'flash', 'promo', 'sale', 'badge', 'explosion', 'pop'],
        viewBox: '0 0 100 100',
        defaultColor: '#FF3B30',
        defaultScale: 28,
        renderSvg: (fill, stroke, sw) => {
            const pts = [];
            const spikes = 12;
            for (let i = 0; i < spikes * 2; i++) {
                const r = i % 2 === 0 ? 44 : 30;
                const angle = (Math.PI / spikes) * i - Math.PI / 2;
                pts.push(`${(50 + Math.cos(angle) * r).toFixed(1)},${(50 + Math.sin(angle) * r).toFixed(1)}`);
            }
            return `<polygon points="${pts.join(' ')}" fill="${fill}" stroke="${stroke}" stroke-width="${sw}" stroke-linejoin="round"/>`;
        }
    },
    {
        id: 'sunburst-rays',
        name: 'Flash Rays',
        category: 'flashes',
        keywords: ['rays', 'sun', 'flash', 'burst', 'highlight', 'accent'],
        viewBox: '0 0 100 100',
        defaultColor: '#FFD60A',
        defaultScale: 26,
        isStrokeShape: true,
        defaultStrokeWidth: 6,
        renderSvg: (fill, stroke, sw) => {
            const w = sw > 0 ? sw : 6;
            return `<g fill="none" stroke="${fill}" stroke-width="${w}" stroke-linecap="round">
                <line x1="50" y1="10" x2="50" y2="24"/>
                <line x1="50" y1="76" x2="50" y2="90"/>
                <line x1="10" y1="50" x2="24" y2="50"/>
                <line x1="76" y1="50" x2="90" y2="50"/>
                <line x1="22" y1="22" x2="32" y2="32"/>
                <line x1="68" y1="68" x2="78" y2="78"/>
                <line x1="78" y1="22" x2="68" y2="32"/>
                <line x1="32" y1="68" x2="22" y2="78"/>
            </g>`;
        }
    },
    {
        id: 'highlight-pop',
        name: 'Pop Accent',
        category: 'flashes',
        keywords: ['pop', 'flash', 'accent', 'lines', 'comic', 'emphasis'],
        viewBox: '0 0 100 100',
        defaultColor: '#FFFFFF',
        defaultScale: 22,
        isStrokeShape: true,
        defaultStrokeWidth: 7,
        renderSvg: (fill, stroke, sw) => {
            const w = sw > 0 ? sw : 7;
            return `<g fill="none" stroke="${fill}" stroke-width="${w}" stroke-linecap="round">
                <line x1="22" y1="72" x2="42" y2="52"/>
                <line x1="16" y1="42" x2="36" y2="38"/>
                <line x1="52" y1="18" x2="48" y2="38"/>
                <line x1="76" y1="28" x2="60" y2="44"/>
                <line x1="84" y1="58" x2="64" y2="56"/>
            </g>`;
        }
    },
    {
        id: 'glow-orb',
        name: 'Glow Aura',
        category: 'flashes',
        keywords: ['glow', 'aura', 'light', 'flare', 'soft', 'radial'],
        viewBox: '0 0 100 100',
        defaultColor: '#32ADE6',
        defaultScale: 45,
        renderSvg: (fill) =>
            `<defs>
                <radialGradient id="glowGrad" cx="50%" cy="50%" r="50%">
                    <stop offset="0%" stop-color="${fill}" stop-opacity="0.9"/>
                    <stop offset="55%" stop-color="${fill}" stop-opacity="0.35"/>
                    <stop offset="100%" stop-color="${fill}" stop-opacity="0"/>
                </radialGradient>
            </defs>
            <circle cx="50" cy="50" r="48" fill="url(#glowGrad)"/>`
    },

    // ================= ARROWS & CALLOUTS =================
    {
        id: 'arrow-straight',
        name: 'Bold Arrow',
        category: 'arrows',
        keywords: ['arrow', 'pointer', 'direction', 'right'],
        viewBox: '0 0 100 100',
        defaultColor: '#FFFFFF',
        defaultScale: 24,
        renderSvg: (fill, stroke, sw) =>
            `<path d="M12 42 L58 42 L58 24 L88 50 L58 76 L58 58 L12 58 Z" fill="${fill}" stroke="${stroke}" stroke-width="${sw}" stroke-linejoin="round"/>`
    },
    {
        id: 'arrow-curved-up',
        name: 'Curved Arrow',
        category: 'arrows',
        keywords: ['arrow', 'curved', 'swoosh', 'callout', 'point'],
        viewBox: '0 0 100 100',
        defaultColor: '#FFFFFF',
        defaultScale: 25,
        isStrokeShape: true,
        defaultStrokeWidth: 7,
        renderSvg: (fill, stroke, sw) => {
            const w = sw > 0 ? sw : 7;
            return `<g fill="none" stroke="${fill}" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round">
                <path d="M16 78 C20 42, 46 26, 80 28"/>
                <polyline points="64,14 82,28 66,44"/>
            </g>`;
        }
    },
    {
        id: 'arrow-loop',
        name: 'Loop Arrow',
        category: 'arrows',
        keywords: ['arrow', 'loop', 'curved', 'handwritten', 'callout'],
        viewBox: '0 0 100 100',
        defaultColor: '#FFD60A',
        defaultScale: 26,
        isStrokeShape: true,
        defaultStrokeWidth: 6.5,
        renderSvg: (fill, stroke, sw) => {
            const w = sw > 0 ? sw : 6.5;
            return `<g fill="none" stroke="${fill}" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round">
                <path d="M16 74 C36 78, 56 54, 48 36 C42 22, 26 30, 32 44 C38 58, 66 54, 82 28"/>
                <polyline points="66,26 83,26 83,43"/>
            </g>`;
        }
    },
    {
        id: 'arrow-dashed-curve',
        name: 'Dashed Arrow',
        category: 'arrows',
        keywords: ['arrow', 'dashed', 'dotted', 'callout', 'step'],
        viewBox: '0 0 100 100',
        defaultColor: '#FFFFFF',
        defaultScale: 26,
        isStrokeShape: true,
        defaultStrokeWidth: 6,
        renderSvg: (fill, stroke, sw) => {
            const w = sw > 0 ? sw : 6;
            const dash = (w * 1.65).toFixed(1);
            const gap = (w * 1.5).toFixed(1);
            return `<g fill="none" stroke="${fill}" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round">
                <path d="M14 76 C24 38, 54 24, 80 30" stroke-dasharray="${dash} ${gap}"/>
                <polyline points="66,18 82,30 66,44"/>
            </g>`;
        }
    },
    {
        id: 'cursor-pointer',
        name: 'Cursor Pointer',
        category: 'arrows',
        keywords: ['cursor', 'click', 'mouse', 'pointer', 'tap'],
        viewBox: '0 0 100 100',
        defaultColor: '#FFFFFF',
        defaultScale: 20,
        renderSvg: (fill, stroke, sw) =>
            `<polygon points="24,14 24,80 41,64 54,88 64,83 51,58 76,58" fill="${fill}" stroke="${stroke}" stroke-width="${Math.max(2, sw)}" stroke-linejoin="round"/>`
    },
    {
        id: 'speech-bubble',
        name: 'Speech Bubble',
        category: 'arrows',
        keywords: ['speech', 'chat', 'bubble', 'message', 'callout', 'comment'],
        viewBox: '0 0 100 100',
        defaultColor: '#007AFF',
        defaultScale: 28,
        renderSvg: (fill, stroke, sw) =>
            `<path d="M18 20 H82 A10 10 0 0 1 92 30 V64 A10 10 0 0 1 82 74 H44 L24 88 V74 H18 A10 10 0 0 1 8 64 V30 A10 10 0 0 1 18 20 Z" fill="${fill}" stroke="${stroke}" stroke-width="${sw}" stroke-linejoin="round"/>`
    },
    {
        id: 'ribbon-banner',
        name: 'Ribbon Banner',
        category: 'arrows',
        keywords: ['ribbon', 'banner', 'tag', 'label', 'promo'],
        viewBox: '0 0 120 50',
        defaultColor: '#FF2D55',
        defaultScale: 38,
        renderSvg: (fill, stroke, sw) =>
            `<path d="M8 10 H112 L102 25 L112 40 H8 L18 25 Z" fill="${fill}" stroke="${stroke}" stroke-width="${sw}" stroke-linejoin="round"/>`
    },

    // ================= BASIC SHAPES =================
    {
        id: 'circle-solid',
        name: 'Circle',
        category: 'shapes',
        keywords: ['circle', 'dot', 'round', 'shape', 'badge'],
        viewBox: '0 0 100 100',
        defaultColor: '#007AFF',
        defaultScale: 28,
        renderSvg: (fill, stroke, sw) =>
            `<circle cx="50" cy="50" r="40" fill="${fill}" stroke="${stroke}" stroke-width="${sw}"/>`
    },
    {
        id: 'circle-ring',
        name: 'Ring',
        category: 'shapes',
        keywords: ['ring', 'circle', 'outline', 'halo', 'frame'],
        viewBox: '0 0 100 100',
        defaultColor: '#FFFFFF',
        defaultScale: 30,
        isStrokeShape: true,
        defaultStrokeWidth: 10,
        renderSvg: (fill, stroke, sw) => {
            const w = sw > 0 ? sw : 10;
            return `<circle cx="50" cy="50" r="38" fill="none" stroke="${fill}" stroke-width="${w}"/>`;
        }
    },
    {
        id: 'rounded-rect',
        name: 'Rounded Box',
        category: 'shapes',
        keywords: ['rectangle', 'box', 'card', 'square', 'pill', 'container'],
        viewBox: '0 0 100 100',
        defaultColor: '#FFFFFF',
        defaultScale: 30,
        renderSvg: (fill, stroke, sw) =>
            `<rect x="10" y="10" width="80" height="80" rx="18" fill="${fill}" stroke="${stroke}" stroke-width="${sw}"/>`
    },
    {
        id: 'pill-shape',
        name: 'Pill Badge',
        category: 'shapes',
        keywords: ['pill', 'capsule', 'tag', 'button', 'badge'],
        viewBox: '0 0 120 56',
        defaultColor: '#34C759',
        defaultScale: 36,
        renderSvg: (fill, stroke, sw) =>
            `<rect x="6" y="6" width="108" height="44" rx="22" fill="${fill}" stroke="${stroke}" stroke-width="${sw}"/>`
    },
    {
        id: 'triangle-shape',
        name: 'Triangle',
        category: 'shapes',
        keywords: ['triangle', 'pyramid', 'shape', 'play'],
        viewBox: '0 0 100 100',
        defaultColor: '#FF9500',
        defaultScale: 26,
        renderSvg: (fill, stroke, sw) =>
            `<polygon points="50,12 88,84 12,84" fill="${fill}" stroke="${stroke}" stroke-width="${sw}" stroke-linejoin="round"/>`
    },
    {
        id: 'star-5pt',
        name: '5-Point Star',
        category: 'shapes',
        keywords: ['star', 'rating', 'favorite', 'review'],
        viewBox: '0 0 100 100',
        defaultColor: '#FFD60A',
        defaultScale: 24,
        renderSvg: (fill, stroke, sw) =>
            `<polygon points="50,10 61,36 90,38 68,57 75,86 50,70 25,86 32,57 10,38 39,36" fill="${fill}" stroke="${stroke}" stroke-width="${sw}" stroke-linejoin="round"/>`
    },
    {
        id: 'hexagon-shape',
        name: 'Hexagon',
        category: 'shapes',
        keywords: ['hexagon', 'polygon', 'shape', 'badge'],
        viewBox: '0 0 100 100',
        defaultColor: '#AF52DE',
        defaultScale: 26,
        renderSvg: (fill, stroke, sw) =>
            `<polygon points="50,8 86,29 86,71 50,92 14,71 14,29" fill="${fill}" stroke="${stroke}" stroke-width="${sw}" stroke-linejoin="round"/>`
    },
    {
        id: 'diamond-shape',
        name: 'Diamond',
        category: 'shapes',
        keywords: ['diamond', 'rhombus', 'gem', 'shape', 'premium'],
        viewBox: '0 0 100 100',
        defaultColor: '#32ADE6',
        defaultScale: 24,
        renderSvg: (fill, stroke, sw) =>
            `<polygon points="50,8 88,50 50,92 12,50" fill="${fill}" stroke="${stroke}" stroke-width="${sw}" stroke-linejoin="round"/>`
    },
    {
        id: 'heart-shape',
        name: 'Heart',
        category: 'shapes',
        keywords: ['heart', 'love', 'like', 'favorite', 'health'],
        viewBox: '0 0 100 100',
        defaultColor: '#FF2D55',
        defaultScale: 24,
        renderSvg: (fill, stroke, sw) =>
            `<path d="M50 86 C50 86 12 61 12 35 C12 21 23 12 35 12 C43 12 48 16 50 22 C52 16 57 12 65 12 C77 12 88 21 88 35 C88 61 50 86 50 86 Z" fill="${fill}" stroke="${stroke}" stroke-width="${sw}" stroke-linejoin="round"/>`
    },

    // ================= BADGES & APP STORE ICONS =================
    {
        id: 'five-stars',
        name: '5-Star Rating',
        category: 'badges',
        keywords: ['stars', 'rating', '5 stars', 'review', 'app store', 'testimonial'],
        viewBox: '0 0 200 44',
        defaultColor: '#FFD60A',
        defaultScale: 45,
        renderSvg: (fill, stroke, sw) => {
            const star = (cx) => {
                const pts = [];
                for (let i = 0; i < 10; i++) {
                    const r = i % 2 === 0 ? 17 : 7.5;
                    const a = (Math.PI / 5) * i - Math.PI / 2;
                    pts.push(`${(cx + Math.cos(a) * r).toFixed(1)},${(22 + Math.sin(a) * r).toFixed(1)}`);
                }
                return `<polygon points="${pts.join(' ')}" fill="${fill}" stroke="${stroke}" stroke-width="${sw}" stroke-linejoin="round"/>`;
            };
            return [22, 61, 100, 139, 178].map(star).join('');
        }
    },
    {
        id: 'verified-check',
        name: 'Verified Badge',
        category: 'badges',
        keywords: ['check', 'verified', 'tick', 'success', 'approve', 'done'],
        viewBox: '0 0 100 100',
        defaultColor: '#34C759',
        defaultScale: 22,
        renderSvg: (fill, stroke, sw) =>
            `<circle cx="50" cy="50" r="40" fill="${fill}" stroke="${stroke}" stroke-width="${sw}"/>
             <polyline points="32,51 45,64 70,37" fill="none" stroke="#FFFFFF" stroke-width="9" stroke-linecap="round" stroke-linejoin="round"/>`
    },
    {
        id: 'award-seal',
        name: 'Award Seal',
        category: 'badges',
        keywords: ['award', 'seal', 'winner', 'badge', 'featured', 'app store'],
        viewBox: '0 0 100 100',
        defaultColor: '#FFD60A',
        defaultScale: 26,
        renderSvg: (fill, stroke, sw) =>
            `<circle cx="50" cy="40" r="28" fill="${fill}" stroke="${stroke}" stroke-width="${sw}"/>
             <polygon points="35,62 28,92 44,82 50,92 50,65" fill="${fill}" opacity="0.85"/>
             <polygon points="65,62 72,92 56,82 50,92 50,65" fill="${fill}" opacity="0.85"/>
             <polygon points="50,23 55,34 67,35 58,43 60,55 50,49 40,55 42,43 33,35 45,34" fill="#FFFFFF"/>`
    },
    {
        id: 'crown-pro',
        name: 'Crown / Pro',
        category: 'badges',
        keywords: ['crown', 'pro', 'premium', 'king', 'vip', 'winner'],
        viewBox: '0 0 100 100',
        defaultColor: '#FFD60A',
        defaultScale: 24,
        renderSvg: (fill, stroke, sw) =>
            `<path d="M14 74 L10 30 L34 48 L50 20 L66 48 L90 30 L86 74 Z M14 80 H86 V88 H14 Z" fill="${fill}" stroke="${stroke}" stroke-width="${sw}" stroke-linejoin="round"/>`
    },
    {
        id: 'fire-hot',
        name: 'Fire / Trending',
        category: 'badges',
        keywords: ['fire', 'flame', 'hot', 'trending', 'streak'],
        viewBox: '0 0 100 100',
        defaultColor: '#FF6B00',
        defaultScale: 22,
        renderSvg: (fill, stroke, sw) =>
            `<path d="M52 10 C52 10 78 30 78 58 C78 76 66 90 50 90 C34 90 22 76 22 58 C22 44 30 34 36 28 C36 38 42 44 46 44 C42 32 52 10 52 10 Z" fill="${fill}" stroke="${stroke}" stroke-width="${sw}" stroke-linejoin="round"/>`
    },
    {
        id: 'shield-secure',
        name: 'Security Shield',
        category: 'badges',
        keywords: ['shield', 'security', 'privacy', 'safe', 'protect'],
        viewBox: '0 0 100 100',
        defaultColor: '#007AFF',
        defaultScale: 24,
        renderSvg: (fill, stroke, sw) =>
            `<path d="M50 10 L84 23 V48 C84 70 69 84 50 91 C31 84 16 70 16 48 V23 Z" fill="${fill}" stroke="${stroke}" stroke-width="${sw}" stroke-linejoin="round"/>
             <polyline points="36,50 46,60 66,39" fill="none" stroke="#FFFFFF" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"/>`
    },
    {
        id: 'rocket-launch',
        name: 'Rocket',
        category: 'badges',
        keywords: ['rocket', 'launch', 'fast', 'boost', 'speed', 'growth'],
        viewBox: '0 0 100 100',
        defaultColor: '#FF3B30',
        defaultScale: 24,
        renderSvg: (fill, stroke, sw) =>
            `<path d="M50 10 C66 22 72 42 70 62 L84 74 L70 78 L64 68 H36 L30 78 L16 74 L30 62 C28 42 34 22 50 10 Z" fill="${fill}" stroke="${stroke}" stroke-width="${sw}" stroke-linejoin="round"/>
             <circle cx="50" cy="40" r="8" fill="#FFFFFF"/>
             <path d="M42 74 L50 90 L58 74 Z" fill="#FFD60A"/>`
    },
    {
        id: 'play-button',
        name: 'Play Button',
        category: 'badges',
        keywords: ['play', 'video', 'media', 'music', 'stream'],
        viewBox: '0 0 100 100',
        defaultColor: '#FF2D55',
        defaultScale: 22,
        renderSvg: (fill, stroke, sw) =>
            `<circle cx="50" cy="50" r="40" fill="${fill}" stroke="${stroke}" stroke-width="${sw}"/>
             <polygon points="41,32 71,50 41,68" fill="#FFFFFF" stroke-linejoin="round"/>`
    },
    {
        id: 'bell-notify',
        name: 'Notification Bell',
        category: 'badges',
        keywords: ['bell', 'notification', 'alert', 'reminder'],
        viewBox: '0 0 100 100',
        defaultColor: '#FF9500',
        defaultScale: 22,
        renderSvg: (fill, stroke, sw) =>
            `<path d="M50 12 C34 12 24 24 24 42 V60 L14 72 H86 L76 60 V42 C76 24 66 12 50 12 Z" fill="${fill}" stroke="${stroke}" stroke-width="${sw}" stroke-linejoin="round"/>
             <path d="M40 76 A10 10 0 0 0 60 76 Z" fill="${fill}"/>`
    },

    // ================= DECORATIVE / ABSTRACT =================
    {
        id: 'organic-blob-1',
        name: 'Organic Blob',
        category: 'decorative',
        keywords: ['blob', 'organic', 'abstract', 'wave', 'background'],
        viewBox: '0 0 100 100',
        defaultColor: '#AF52DE',
        defaultScale: 42,
        renderSvg: (fill, stroke, sw) =>
            `<path d="M68 15 C84 23 92 43 87 62 C82 81 63 92 44 89 C25 86 11 71 11 51 C11 31 24 14 43 11 C53 9 60 11 68 15 Z" fill="${fill}" stroke="${stroke}" stroke-width="${sw}"/>`
    },
    {
        id: 'dots-grid',
        name: 'Dot Grid',
        category: 'decorative',
        keywords: ['dots', 'grid', 'halftone', 'pattern', 'decor'],
        viewBox: '0 0 100 100',
        defaultColor: '#FFFFFF',
        defaultScale: 28,
        renderSvg: (fill) => {
            const dots = [];
            for (let r = 0; r < 4; r++) {
                for (let c = 0; c < 4; c++) {
                    dots.push(`<circle cx="${17 + c * 22}" cy="${17 + r * 22}" r="5.5" fill="${fill}"/>`);
                }
            }
            return dots.join('');
        }
    },
    {
        id: 'squiggle-wave',
        name: 'Squiggle Wave',
        category: 'decorative',
        keywords: ['wave', 'squiggle', 'underline', 'line', 'decor'],
        viewBox: '0 0 120 48',
        defaultColor: '#32ADE6',
        defaultScale: 38,
        isStrokeShape: true,
        defaultStrokeWidth: 8,
        renderSvg: (fill, stroke, sw) => {
            const w = sw > 0 ? sw : 8;
            return `<path d="M8 28 Q 21 12, 34 28 T 60 28 T 86 28 T 112 28" fill="none" stroke="${fill}" stroke-width="${w}" stroke-linecap="round"/>`;
        }
    },
    {
        id: 'brush-underline',
        name: 'Brush Underline',
        category: 'decorative',
        keywords: ['underline', 'swash', 'brush', 'accent', 'highlight', 'text'],
        viewBox: '0 0 160 44',
        defaultColor: '#FFD60A',
        defaultScale: 45,
        isStrokeShape: true,
        defaultStrokeWidth: 9,
        renderSvg: (fill, stroke, sw) => {
            const w = sw > 0 ? sw : 9;
            return `<path d="M6 28 Q 80 10, 154 24" fill="none" stroke="${fill}" stroke-width="${w}" stroke-linecap="round"/>`;
        }
    },
    {
        id: 'confetti-burst',
        name: 'Confetti',
        category: 'decorative',
        keywords: ['confetti', 'party', 'celebrate', 'win', 'festive'],
        viewBox: '0 0 100 100',
        defaultColor: '#FFD60A',
        defaultScale: 32,
        renderSvg: (fill) =>
            `<rect x="18" y="20" width="14" height="7" rx="3" transform="rotate(-25 25 23)" fill="${fill}"/>
             <rect x="68" y="16" width="14" height="7" rx="3" transform="rotate(30 75 19)" fill="#FF2D55"/>
             <circle cx="48" cy="22" r="5" fill="#32ADE6"/>
             <circle cx="20" cy="64" r="5.5" fill="#34C759"/>
             <rect x="70" y="64" width="14" height="7" rx="3" transform="rotate(-35 77 67)" fill="#AF52DE"/>
             <circle cx="52" cy="78" r="5" fill="${fill}"/>
             <rect x="40" y="46" width="14" height="7" rx="3" transform="rotate(15 47 49)" fill="#FF9500"/>`
    }
];

// Cache of rendered SVG HTMLImageElements
const _elementImageCache = new Map();
const _onlineSearchCache = new Map();
const _onlineSvgCache = new Map();

function getElementDefinition(shapeId) {
    return ELEMENTS_LIBRARY.find(el => el.id === shapeId) || null;
}

function getElementSvgString(shapeId, fillColor, strokeColor = '#FFFFFF', strokeWidth = null) {
    const def = getElementDefinition(shapeId);
    if (!def) return '';
    const fill = fillColor || def.defaultColor || '#FFFFFF';
    const stroke = strokeColor || '#FFFFFF';
    let sw = (strokeWidth !== undefined && strokeWidth !== null) ? Number(strokeWidth) : 0;
    if (def.isStrokeShape && (!sw || sw <= 0)) {
        sw = def.defaultStrokeWidth || 7;
    }
    const inner = def.renderSvg(fill, stroke, sw);

    // Pad viewBox slightly when stroke is very thick so edges never clip
    let viewBox = def.viewBox;
    const extraPad = def.isStrokeShape ? Math.max(0, (sw - 14) / 2) : Math.max(0, sw / 2);
    if (extraPad > 0) {
        const vb = def.viewBox.trim().split(/[\s,]+/).map(Number);
        if (vb.length === 4 && vb[2] > 0 && vb[3] > 0) {
            const p = Number(extraPad.toFixed(2));
            viewBox = `${(vb[0] - p).toFixed(2)} ${(vb[1] - p).toFixed(2)} ${(vb[2] + p * 2).toFixed(2)} ${(vb[3] + p * 2).toFixed(2)}`;
        }
    }
    return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="${viewBox}">${inner}</svg>`;
}

function getElementSvgDataUrl(shapeId, fillColor, strokeColor = '#FFFFFF', strokeWidth = null) {
    const svg = getElementSvgString(shapeId, fillColor, strokeColor, strokeWidth);
    if (!svg) return '';
    return 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(svg);
}

function getElementImage(shapeId, fillColor, strokeColor = '#FFFFFF', strokeWidth = null, onLoadCallback = null) {
    const def = getElementDefinition(shapeId);
    if (!def) return null;
    const fill = fillColor || def.defaultColor || '#FFFFFF';
    const stroke = strokeColor || '#FFFFFF';
    let sw = (strokeWidth !== undefined && strokeWidth !== null) ? Number(strokeWidth) : 0;
    if (def.isStrokeShape && (!sw || sw <= 0)) {
        sw = def.defaultStrokeWidth || 7;
    }
    const key = `shape|${shapeId}|${fill}|${stroke}|${sw}`;

    return _loadCachedSvgDataUrl(key, getElementSvgDataUrl(shapeId, fill, stroke, sw), onLoadCallback);
}

/**
 * Sanitize untrusted SVG markup (imported files, pasted SVG, online Iconify icons, or AI-generated SVGs).
 * Strips dangerous elements/attributes and ensures xmlns + explicit dimensions/viewBox for canvas rendering.
 */
function sanitizeSvgContent(rawSvg) {
    if (!rawSvg || typeof rawSvg !== 'string') return '';
    const trimmed = rawSvg.trim();
    if (!trimmed.includes('<svg')) return '';

    try {
        const parser = new DOMParser();
        const doc = parser.parseFromString(trimmed, 'image/svg+xml');
        const parseError = doc.querySelector('parsererror');
        const svgEl = doc.querySelector('svg');
        if (parseError || !svgEl) return '';

        // Remove unsafe elements
        const blockedTags = ['script', 'foreignObject', 'iframe', 'object', 'embed', 'link', 'meta', 'style'];
        blockedTags.forEach(tag => {
            svgEl.querySelectorAll(tag).forEach(el => el.remove());
        });

        // Strip event handlers and javascript: hrefs across all nodes
        const allNodes = [svgEl, ...svgEl.querySelectorAll('*')];
        allNodes.forEach(node => {
            Array.from(node.attributes).forEach(attr => {
                const name = attr.name.toLowerCase();
                const val = (attr.value || '').trim().toLowerCase();
                if (name.startsWith('on') || val.startsWith('javascript:') || val.startsWith('data:text/html')) {
                    node.removeAttribute(attr.name);
                }
            });
        });

        if (!svgEl.getAttribute('xmlns')) {
            svgEl.setAttribute('xmlns', 'http://www.w3.org/2000/svg');
        }

        // Ensure viewBox exists so aspect ratio and scaling work predictably on canvas
        if (!svgEl.getAttribute('viewBox')) {
            const w = parseFloat(svgEl.getAttribute('width')) || 100;
            const h = parseFloat(svgEl.getAttribute('height')) || 100;
            svgEl.setAttribute('viewBox', `0 0 ${w} ${h}`);
        }

        // Normalize root width/height to viewBox dimensions so HTMLImageElement has non-zero naturalWidth/Height
        const vb = (svgEl.getAttribute('viewBox') || '0 0 100 100').trim().split(/[\s,]+/).map(Number);
        if (vb.length === 4 && vb[2] > 0 && vb[3] > 0) {
            svgEl.setAttribute('width', String(vb[2]));
            svgEl.setAttribute('height', String(vb[3]));
        }

        return new XMLSerializer().serializeToString(svgEl);
    } catch (e) {
        return '';
    }
}

/**
 * Detect whether an SVG looks monochrome (uses currentColor or <= 1 explicit color),
 * so we know whether to enable single-color tinting by default on import.
 */
function isSvgMonochrome(svgContent) {
    if (!svgContent) return false;
    if (/currentColor/i.test(svgContent)) return true;
    const colorMatches = svgContent.match(/#[0-9a-fA-F]{3,8}\b/g) || [];
    const unique = new Set(colorMatches.map(c => c.toLowerCase()));
    return unique.size <= 1;
}

const _SVG_SHAPE_TAGS = new Set(['path', 'circle', 'ellipse', 'rect', 'polygon', 'polyline', 'line']);

function _getSvgNodeProp(node, prop) {
    if (node.style && node.style.getPropertyValue) {
        const styleVal = node.style.getPropertyValue(prop);
        if (styleVal && styleVal.trim()) return styleVal.trim();
    }
    const attrVal = node.getAttribute(prop);
    return attrVal !== null ? attrVal.trim() : null;
}

function _setSvgNodeProp(node, prop, value) {
    if (node.style && node.style.removeProperty) {
        node.style.removeProperty(prop);
        if (node.getAttribute('style') === '') {
            node.removeAttribute('style');
        }
    }
    node.setAttribute(prop, String(value));
}

function _parseViewBox(svgEl) {
    const vb = (svgEl.getAttribute('viewBox') || '0 0 100 100').trim().split(/[\s,]+/).map(Number);
    if (vb.length === 4 && vb[2] > 0 && vb[3] > 0) {
        return { x: vb[0], y: vb[1], w: vb[2], h: vb[3], size: Math.max(vb[2], vb[3]) };
    }
    return { x: 0, y: 0, w: 100, h: 100, size: 100 };
}

function _analyzeSvgElement(svgEl) {
    const vb = _parseViewBox(svgEl);
    let strokedCount = 0;
    let filledOnlyCount = 0;
    const strokeWidths = [];

    function walk(node, inherited) {
        if (!node || node.nodeType !== 1) return;
        const tag = node.tagName.toLowerCase();
        if (tag === 'defs' || tag === 'clippath' || tag === 'mask' || tag === 'title' || tag === 'desc') return;

        const ownFill = _getSvgNodeProp(node, 'fill');
        const ownStroke = _getSvgNodeProp(node, 'stroke');
        const ownSw = _getSvgNodeProp(node, 'stroke-width');

        const cur = {
            fill: ownFill !== null ? ownFill : inherited.fill,
            stroke: ownStroke !== null ? ownStroke : inherited.stroke,
            strokeWidth: ownSw !== null ? parseFloat(ownSw) : inherited.strokeWidth,
            hasExplicitSw: ownSw !== null ? true : inherited.hasExplicitSw
        };

        if (_SVG_SHAPE_TAGS.has(tag)) {
            const hasStroke = Boolean(cur.stroke && cur.stroke.toLowerCase() !== 'none');
            const hasFill = Boolean(cur.fill && cur.fill.toLowerCase() !== 'none');
            if (hasStroke) {
                strokedCount++;
                const swVal = Number.isFinite(cur.strokeWidth) && cur.strokeWidth > 0 ? cur.strokeWidth : 1;
                strokeWidths.push(swVal);
            } else if (hasFill) {
                filledOnlyCount++;
            }
        }

        for (let i = 0; i < node.children.length; i++) {
            walk(node.children[i], cur);
        }
    }

    walk(svgEl, { fill: 'black', stroke: 'none', strokeWidth: 1, hasExplicitSw: false });

    const isStrokeBased = strokedCount > 0 && strokedCount >= filledOnlyCount;
    let baseStrokeWidth = 0;
    if (isStrokeBased && strokeWidths.length > 0) {
        strokeWidths.sort((a, b) => a - b);
        baseStrokeWidth = strokeWidths[Math.floor(strokeWidths.length / 2)];
    }
    const defaultNormalizedWidth = isStrokeBased && baseStrokeWidth > 0
        ? Math.max(0.5, Math.min(24, Math.round((baseStrokeWidth / vb.size) * 100 * 2) / 2))
        : 0;

    return {
        isStrokeBased,
        vb,
        baseStrokeWidth,
        defaultNormalizedWidth
    };
}

/**
 * Inspect an SVG string to determine if it is stroke-based (like Lucide/Tabler line icons)
 * or fill-based (like MDI/FontAwesome solid icons) and compute its normalized stroke width.
 */
function analyzeSvgStroke(svgContent) {
    const clean = sanitizeSvgContent(svgContent);
    if (!clean) {
        return { isStrokeBased: false, baseStrokeWidth: 0, defaultNormalizedWidth: 0, vb: { x: 0, y: 0, w: 100, h: 100, size: 100 } };
    }
    try {
        const parser = new DOMParser();
        const doc = parser.parseFromString(clean, 'image/svg+xml');
        const svgEl = doc.querySelector('svg');
        if (!svgEl) {
            return { isStrokeBased: false, baseStrokeWidth: 0, defaultNormalizedWidth: 0, vb: { x: 0, y: 0, w: 100, h: 100, size: 100 } };
        }
        return _analyzeSvgElement(svgEl);
    } catch (e) {
        return { isStrokeBased: false, baseStrokeWidth: 0, defaultNormalizedWidth: 0, vb: { x: 0, y: 0, w: 100, h: 100, size: 100 } };
    }
}

/**
 * Prepare custom SVG markup for rendering, optionally applying a fillColor tint
 * and/or strokeWidth thickness adjustment (works for both stroke-based and filled SVGs).
 */
function prepareCustomSvgString(svgContent, fillColor = null, useCustomColor = false, strokeWidth = null, strokeColor = null) {
    const clean = sanitizeSvgContent(svgContent);
    if (!clean) return '';

    const hasRecolor = Boolean(useCustomColor && fillColor);
    const hasStrokeAdjust = strokeWidth !== null && strokeWidth !== undefined && Number.isFinite(Number(strokeWidth));
    if (!hasRecolor && !hasStrokeAdjust) return clean;

    try {
        const parser = new DOMParser();
        const doc = parser.parseFromString(clean, 'image/svg+xml');
        const svgEl = doc.querySelector('svg');
        if (!svgEl) return clean;

        if (hasRecolor) {
            svgEl.setAttribute('color', fillColor);
            const shapeNodes = svgEl.querySelectorAll('path, circle, ellipse, rect, polygon, polyline, line, g');
            let hadExplicitPaint = false;

            shapeNodes.forEach(node => {
                const fillAttr = _getSvgNodeProp(node, 'fill');
                const strokeAttr = _getSvgNodeProp(node, 'stroke');
                if (fillAttr && fillAttr.toLowerCase() !== 'none' && !fillAttr.startsWith('url(')) {
                    _setSvgNodeProp(node, 'fill', fillColor);
                    hadExplicitPaint = true;
                }
                if (strokeAttr && strokeAttr.toLowerCase() !== 'none' && !strokeAttr.startsWith('url(')) {
                    _setSvgNodeProp(node, 'stroke', fillColor);
                    hadExplicitPaint = true;
                }
            });

            if (!hadExplicitPaint) {
                svgEl.setAttribute('fill', fillColor);
            }
        }

        if (hasStrokeAdjust) {
            const info = _analyzeSvgElement(svgEl);
            const sw = Number(strokeWidth);
            const vb = info.vb;

            if (info.isStrokeBased && sw > 0 && info.baseStrokeWidth > 0) {
                const targetSvgSw = sw * (vb.size / 100);
                const scale = targetSvgSw / info.baseStrokeWidth;

                if (Math.abs(scale - 1) > 0.01) {
                    const walkScale = (node, hasAncestorExplicitSw, inheritedStroke) => {
                        if (!node || node.nodeType !== 1) return;
                        const tag = node.tagName.toLowerCase();
                        if (tag === 'defs' || tag === 'clippath' || tag === 'mask') return;

                        const ownStroke = _getSvgNodeProp(node, 'stroke');
                        const curStroke = ownStroke !== null ? ownStroke : inheritedStroke;
                        const ownSw = _getSvgNodeProp(node, 'stroke-width');
                        let explicitSw = hasAncestorExplicitSw;

                        if (ownSw !== null) {
                            const parsed = parseFloat(ownSw);
                            if (Number.isFinite(parsed) && parsed > 0) {
                                _setSvgNodeProp(node, 'stroke-width', Number((parsed * scale).toFixed(3)));
                                explicitSw = true;
                            }
                        } else if (_SVG_SHAPE_TAGS.has(tag) && curStroke && curStroke.toLowerCase() !== 'none' && !explicitSw) {
                            _setSvgNodeProp(node, 'stroke-width', Number(targetSvgSw.toFixed(3)));
                        }

                        for (let i = 0; i < node.children.length; i++) {
                            walkScale(node.children[i], explicitSw, curStroke);
                        }
                    };

                    walkScale(svgEl, false, 'none');

                    // Pad viewBox when thickening so strokes never clip at SVG boundaries
                    if (targetSvgSw > info.baseStrokeWidth) {
                        const pad = (targetSvgSw - info.baseStrokeWidth) / 2;
                        const nx = vb.x - pad;
                        const ny = vb.y - pad;
                        const nw = vb.w + pad * 2;
                        const nh = vb.h + pad * 2;
                        svgEl.setAttribute('viewBox', `${nx.toFixed(3)} ${ny.toFixed(3)} ${nw.toFixed(3)} ${nh.toFixed(3)}`);
                        svgEl.setAttribute('width', nw.toFixed(3));
                        svgEl.setAttribute('height', nh.toFixed(3));
                    }
                }
            } else if (!info.isStrokeBased && sw > 0) {
                const targetSvgSw = sw * (vb.size / 100);
                const effectiveStrokeColor = strokeColor || fillColor || '#FFFFFF';

                const walkOutline = (node, inheritedFill) => {
                    if (!node || node.nodeType !== 1) return;
                    const tag = node.tagName.toLowerCase();
                    if (tag === 'defs' || tag === 'clippath' || tag === 'mask') return;

                    const ownFill = _getSvgNodeProp(node, 'fill');
                    const curFill = ownFill !== null ? ownFill : inheritedFill;

                    if (_SVG_SHAPE_TAGS.has(tag) && curFill && curFill.toLowerCase() !== 'none') {
                        _setSvgNodeProp(node, 'stroke', effectiveStrokeColor);
                        _setSvgNodeProp(node, 'stroke-width', Number(targetSvgSw.toFixed(3)));
                        _setSvgNodeProp(node, 'stroke-linejoin', 'round');
                        _setSvgNodeProp(node, 'stroke-linecap', 'round');
                        _setSvgNodeProp(node, 'paint-order', 'stroke fill');
                    }

                    for (let i = 0; i < node.children.length; i++) {
                        walkOutline(node.children[i], curFill);
                    }
                };

                walkOutline(svgEl, 'black');

                const pad = targetSvgSw / 2;
                const nx = vb.x - pad;
                const ny = vb.y - pad;
                const nw = vb.w + pad * 2;
                const nh = vb.h + pad * 2;
                svgEl.setAttribute('viewBox', `${nx.toFixed(3)} ${ny.toFixed(3)} ${nw.toFixed(3)} ${nh.toFixed(3)}`);
                svgEl.setAttribute('width', nw.toFixed(3));
                svgEl.setAttribute('height', nh.toFixed(3));
            }
        }

        return new XMLSerializer().serializeToString(svgEl);
    } catch (e) {
        return clean;
    }
}

function getCustomSvgImage(svgContent, fillColor = null, useCustomColor = false, strokeWidth = null, strokeColor = null, onLoadCallback = null) {
    if (typeof strokeWidth === 'function') {
        onLoadCallback = strokeWidth;
        strokeWidth = null;
        strokeColor = null;
    }
    const prepared = prepareCustomSvgString(svgContent, fillColor, useCustomColor, strokeWidth, strokeColor);
    if (!prepared) return null;
    const key = `svg|${prepared}`;
    const dataUrl = 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(prepared);
    return _loadCachedSvgDataUrl(key, dataUrl, onLoadCallback);
}

function _loadCachedSvgDataUrl(key, dataUrl, onLoadCallback) {
    const cached = _elementImageCache.get(key);
    if (cached) {
        if (cached.complete && cached.naturalWidth > 0) {
            return cached;
        }
        if (onLoadCallback) {
            cached._callbacks.push(onLoadCallback);
        }
        return null;
    }

    const img = new Image();
    img._callbacks = onLoadCallback ? [onLoadCallback] : [];
    img.onload = () => {
        const cbs = img._callbacks || [];
        img._callbacks = [];
        cbs.forEach(cb => {
            try { cb(img); } catch (e) { /* ignore */ }
        });
    };
    img.src = dataUrl;
    _elementImageCache.set(key, img);
    return img.complete && img.naturalWidth > 0 ? img : null;
}

/**
 * Search 200,000+ open-source vector icons & shapes online via Iconify API (CORS-enabled, no key).
 * Returns array of icon identifiers like ["mdi:flash", "lucide:zap", ...].
 */
async function searchOnlineElements(query, limit = 48) {
    const q = (query || '').trim();
    if (!q) return [];
    const cacheKey = `${q.toLowerCase()}|${limit}`;
    if (_onlineSearchCache.has(cacheKey)) {
        return _onlineSearchCache.get(cacheKey);
    }

    const url = `https://api.iconify.design/search?query=${encodeURIComponent(q)}&limit=${limit}`;
    const resp = await fetch(url);
    if (!resp.ok) {
        throw new Error(`Iconify search failed (${resp.status})`);
    }
    const data = await resp.json();
    const icons = Array.isArray(data.icons) ? data.icons : [];
    _onlineSearchCache.set(cacheKey, icons);
    return icons;
}

/**
 * Get preview URL for an Iconify icon (rendered white for dark sidebar tiles).
 */
function getOnlineElementPreviewUrl(iconId) {
    const [prefix, name] = String(iconId).split(':');
    if (!prefix || !name) return '';
    return `https://api.iconify.design/${encodeURIComponent(prefix)}/${encodeURIComponent(name)}.svg?color=%23ffffff`;
}

/**
 * Fetch the raw SVG markup for an Iconify icon so it can be embedded inline (100% self-contained).
 */
async function fetchOnlineElementSvg(iconId) {
    if (_onlineSvgCache.has(iconId)) {
        return _onlineSvgCache.get(iconId);
    }
    const [prefix, name] = String(iconId).split(':');
    if (!prefix || !name) {
        throw new Error(`Invalid icon id: ${iconId}`);
    }
    const url = `https://api.iconify.design/${encodeURIComponent(prefix)}/${encodeURIComponent(name)}.svg`;
    const resp = await fetch(url);
    if (!resp.ok) {
        throw new Error(`Failed to fetch SVG for ${iconId} (${resp.status})`);
    }
    const rawSvg = await resp.text();
    const sanitized = sanitizeSvgContent(rawSvg);
    if (!sanitized) {
        throw new Error(`Invalid SVG returned for ${iconId}`);
    }
    _onlineSvgCache.set(iconId, sanitized);
    return sanitized;
}
