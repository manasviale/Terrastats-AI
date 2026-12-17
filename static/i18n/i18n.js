(function (global) {
  const STORAGE_KEY = "terrastats_lang";
  const DEFAULT_LANGUAGE = "en";

  const SUPPORTED_LANGUAGES = [
    { code: "en", label: "English", englishName: "English", dir: "ltr" },
    { code: "as", label: "অসমীয়া", englishName: "Assamese", dir: "ltr" },
    { code: "bn", label: "বাংলা", englishName: "Bengali", dir: "ltr" },
    { code: "brx", label: "बर'", englishName: "Bodo", dir: "ltr" },
    { code: "doi", label: "डोगरी", englishName: "Dogri", dir: "ltr" },
    { code: "gom", label: "कोंकणी", englishName: "Goan Konkani", dir: "ltr" },
    { code: "gu", label: "ગુજરાતી", englishName: "Gujarati", dir: "ltr" },
    { code: "hi", label: "हिन्दी", englishName: "Hindi", dir: "ltr" },
    { code: "kn", label: "ಕನ್ನಡ", englishName: "Kannada", dir: "ltr" },
    { code: "ks", label: "کٲشُر", englishName: "Kashmiri", dir: "rtl" },
    { code: "mai", label: "मैथिली", englishName: "Maithili", dir: "ltr" },
    { code: "ml", label: "മലയാളം", englishName: "Malayalam", dir: "ltr" },
    { code: "mni", label: "ꯃꯩꯇꯩꯂꯣꯟ", englishName: "Manipuri (Meitei)", dir: "ltr" },
    { code: "mr", label: "मराठी", englishName: "Marathi", dir: "ltr" },
    { code: "ne", label: "नेपाली", englishName: "Nepali", dir: "ltr" },
    { code: "or", label: "ଓଡ଼ିଆ", englishName: "Odia", dir: "ltr" },
    { code: "pa", label: "ਪੰਜਾਬੀ", englishName: "Punjabi", dir: "ltr" },
    { code: "sa", label: "संस्कृतम्", englishName: "Sanskrit", dir: "ltr" },
    { code: "sat", label: "ᱥᱟᱱᱛᱟᱲᱤ", englishName: "Santali", dir: "ltr" },
    { code: "sd", label: "سنڌي", englishName: "Sindhi", dir: "rtl" },
    { code: "ta", label: "தமிழ்", englishName: "Tamil", dir: "ltr" },
    { code: "te", label: "తెలుగు", englishName: "Telugu", dir: "ltr" },
  ];

  const loadedResources = {};
  let currentLanguage = DEFAULT_LANGUAGE;
  let initialized = false;

  function getLanguageMeta(lang = currentLanguage) {
    return SUPPORTED_LANGUAGES.find((item) => item.code === lang) || SUPPORTED_LANGUAGES[0];
  }

  function isSupported(lang) {
    return SUPPORTED_LANGUAGES.some((item) => item.code === lang);
  }

  function isRtl(lang = currentLanguage) {
    return getLanguageMeta(lang).dir === "rtl";
  }

  function getSavedLanguage() {
    try {
      const saved = global.localStorage.getItem(STORAGE_KEY);
      if (saved && isSupported(saved)) {
        return saved;
      }
    } catch {
      // Ignore storage access errors
    }
    return DEFAULT_LANGUAGE;
  }

  function saveLanguage(lang) {
    try {
      global.localStorage.setItem(STORAGE_KEY, lang);
    } catch {
      // Ignore storage access errors
    }
  }

  function resolveKey(obj, key) {
    if (!obj || !key) return undefined;
    return key.split(".").reduce((acc, part) => (acc && acc[part] !== undefined ? acc[part] : undefined), obj);
  }

  function interpolate(template, options = {}) {
    if (typeof template !== "string") return template;
    return template.replace(/\{\{(\w+)\}\}/g, (_, token) =>
      options[token] !== undefined ? String(options[token]) : ""
    );
  }

  function fallbackTranslate(key, options = {}) {
    const hasCount = typeof options.count === "number";
    const pluralKey = hasCount ? `${key}_${options.count === 1 ? "one" : "other"}` : key;
    const activeDict = loadedResources[currentLanguage]?.translation;
    const fallbackDict = loadedResources[DEFAULT_LANGUAGE]?.translation;

    let raw =
      (hasCount ? resolveKey(activeDict, pluralKey) : undefined) ??
      resolveKey(activeDict, key) ??
      (hasCount ? resolveKey(fallbackDict, pluralKey) : undefined) ??
      resolveKey(fallbackDict, key);

    if (raw === undefined) {
      return options.defaultValue !== undefined ? options.defaultValue : key;
    }
    return interpolate(raw, options);
  }

  function t(key, options) {
    if (initialized && global.i18next && typeof global.i18next.t === "function") {
      return global.i18next.t(key, options);
    }
    return fallbackTranslate(key, options);
  }

  function localizeEntity(rawValue, category = "languages") {
    if (!rawValue) return "";
    const normalized = String(rawValue).trim().toUpperCase();
    const key = `entities.${category}.${normalized}`;
    const translated = t(key, { defaultValue: "" });
    if (translated && translated !== key) {
      return translated;
    }
    return String(rawValue);
  }

  async function loadLocale(lang) {
    if (loadedResources[lang]) return loadedResources[lang];
    const response = await fetch(`/static/i18n/locales/${lang}.json?v=3`, { cache: "no-cache" });
    if (!response.ok) {
      throw new Error(`Failed to load locale: ${lang}`);
    }
    const json = await response.json();
    loadedResources[lang] = { translation: json };
    return loadedResources[lang];
  }

  function applyTranslations() {
    const meta = getLanguageMeta(currentLanguage);
    document.documentElement.lang = currentLanguage;
    document.documentElement.dir = meta.dir;
    document.title = t("app.title");

    document.querySelectorAll("[data-i18n]").forEach((el) => {
      const key = el.getAttribute("data-i18n");
      if (key) {
        el.textContent = t(key);
      }
    });

    document.querySelectorAll("[data-i18n-placeholder]").forEach((el) => {
      const key = el.getAttribute("data-i18n-placeholder");
      if (key) {
        el.setAttribute("placeholder", t(key));
      }
    });

    document.querySelectorAll("[data-i18n-aria-label]").forEach((el) => {
      const key = el.getAttribute("data-i18n-aria-label");
      if (key) {
        el.setAttribute("aria-label", t(key));
      }
    });
  }

  async function init() {
    currentLanguage = getSavedLanguage();

    // Load English fallback and active language first, then preload remaining locales
    await Promise.all([
      loadLocale(DEFAULT_LANGUAGE).catch((err) => console.warn("Failed to load fallback locale:", err)),
      currentLanguage !== DEFAULT_LANGUAGE
        ? loadLocale(currentLanguage).catch((err) => console.warn(`Failed to load locale "${currentLanguage}":`, err))
        : Promise.resolve(),
    ]);

    if (global.i18next && typeof global.i18next.init === "function") {
      await global.i18next.init({
        lng: currentLanguage,
        fallbackLng: DEFAULT_LANGUAGE,
        resources: loadedResources,
        interpolation: {
          escapeValue: false,
        },
      });
    }

    initialized = true;
    applyTranslations();
    return currentLanguage;
  }

  async function changeLanguage(lang) {
    const nextLang = isSupported(lang) ? lang : DEFAULT_LANGUAGE;
    if (!loadedResources[nextLang]) {
      try {
        const res = await loadLocale(nextLang);
        if (initialized && global.i18next && typeof global.i18next.addResourceBundle === "function") {
          global.i18next.addResourceBundle(nextLang, "translation", res.translation, true, true);
        }
      } catch {
        // Fallback to English if locale fails to load
      }
    }

    currentLanguage = nextLang;
    saveLanguage(nextLang);

    if (initialized && global.i18next && typeof global.i18next.changeLanguage === "function") {
      await global.i18next.changeLanguage(nextLang);
    }

    applyTranslations();
    return currentLanguage;
  }

  function getLanguage() {
    return currentLanguage;
  }

  global.TerraStatsI18n = {
    SUPPORTED_LANGUAGES,
    init,
    changeLanguage,
    t,
    localizeEntity,
    getLanguage,
    getLanguageMeta,
    isRtl,
    applyTranslations,
  };
})(window);
