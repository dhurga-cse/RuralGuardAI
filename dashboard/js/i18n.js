// RuralGuard AI - Internationalization Module

class I18n {
    constructor() {
        this.currentLanguage = localStorage.getItem('language') || 'english';
        this.translations = {};
        this.loadTranslations();
    }

    async loadTranslations() {
        try {
            const englishRes = await fetch('i18n/english.json');
            const tamilRes = await fetch('i18n/tamil.json');
            
            this.translations.english = await englishRes.json();
            this.translations.tamil = await tamilRes.json();
            
            this.updateUI();
        } catch (error) {
            console.error('Failed to load translations:', error);
        }
    }

    t(key) {
        return this.translations[this.currentLanguage]?.[key] || key;
    }

    setLanguage(lang) {
        this.currentLanguage = lang;
        localStorage.setItem('language', lang);
        this.updateUI();
    }

    getLanguage() {
        return this.currentLanguage;
    }

    updateUI() {
        // Update all elements with data-i18n attribute
        document.querySelectorAll('[data-i18n]').forEach(element => {
            const key = element.getAttribute('data-i18n');
            element.textContent = this.t(key);
        });

        // Update placeholders
        document.querySelectorAll('[data-i18n-placeholder]').forEach(element => {
            const key = element.getAttribute('data-i18n-placeholder');
            element.placeholder = this.t(key);
        });

        // Update titles
        document.querySelectorAll('[data-i18n-title]').forEach(element => {
            const key = element.getAttribute('data-i18n-title');
            element.title = this.t(key);
        });

        // Update language toggle button
        const langBtn = document.getElementById('languageToggle');
        if (langBtn) {
            langBtn.textContent = this.currentLanguage === 'english' ? 'தமிழ்' : 'English';
        }
    }

    toggleLanguage() {
        const newLang = this.currentLanguage === 'english' ? 'tamil' : 'english';
        this.setLanguage(newLang);
    }
}

// Global instance
const i18n = new I18n();
