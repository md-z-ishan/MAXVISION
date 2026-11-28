import React, { useState, useEffect } from 'react';
import {
  FaMapMarkerAlt, FaClock, FaPhone, FaDirections, FaStore,
  FaWhatsapp, FaCopy, FaCheck, FaSearch
} from 'react-icons/fa';
import { motion, AnimatePresence } from 'framer-motion';
import axios from '../api/axios';

// Fallback static list (Preserves existing locations - nothing deleted)
const STATIC_STORES = [
  {
    id: 1,
    name: "MAXVISION",
    tagline: "Flagship Store",
    address_line: "Shop 4, Sheetal Tower, Taxi Stand, Main Road",
    area: "Taxi Stand, Main Road",
    city: "Ranchi",
    state: "Jharkhand",
    pincode: "834001",
    phone_primary: "7485067874",
    phone_secondary: "7033353140",
    whatsapp: "917485067874",
    opening_time: "10:00:00",
    closing_time: "20:30:00",
    maps_url: "https://www.google.com/maps/search/?api=1&query=Sheetal+Tower+Taxi+Stand+Main+Road+Ranchi+Jharkhand",
    embed_url: "https://www.google.com/maps?q=Sheetal+Tower+Taxi+Stand+Main+Road+Ranchi+Jharkhand&output=embed",
    status: "flagship",
    is_pickup_point: true,
    display_order: 1,
    is_visible: true,
  },
  {
    id: 2,
    name: "Optics World",
    tagline: null,
    address_line: "Sunita Mall, Near Argora Chowk",
    area: "Argora Chowk",
    city: "Ranchi",
    state: "Jharkhand",
    pincode: "834002",
    phone_primary: "07947125752",
    phone_secondary: "7033353140",
    whatsapp: null,
    opening_time: "10:00:00",
    closing_time: "20:30:00",
    maps_url: "https://www.google.com/maps/place/23%C2%B021'15.0%22N+85%C2%B017'58.6%22E/@23.354167,85.299611,17z",
    embed_url: "https://www.google.com/maps?q=23.354167,85.299611&hl=en&z=16&output=embed",
    status: "active",
    is_pickup_point: false,
    display_order: 2,
    is_visible: true,
  },
  {
    id: 3,
    name: "MAXVISION – Daily Market",
    tagline: "Opening Soon",
    address_line: "Daily Market",
    area: "Daily Market",
    city: "Ranchi",
    state: "Jharkhand",
    pincode: "834001",
    phone_primary: null,
    phone_secondary: null,
    whatsapp: null,
    opening_time: "10:00:00",
    closing_time: "20:00:00",
    maps_url: null,
    embed_url: null,
    status: "opening_soon",
    is_pickup_point: false,
    display_order: 3,
    is_visible: true,
  },
  {
    id: 4,
    name: "MAXVISION – Over Bridge",
    tagline: "Opening Soon",
    address_line: "Over Bridge",
    area: "Over Bridge",
    city: "Ranchi",
    state: "Jharkhand",
    pincode: "834001",
    phone_primary: null,
    phone_secondary: null,
    whatsapp: null,
    opening_time: "10:00:00",
    closing_time: "20:00:00",
    maps_url: null,
    embed_url: null,
    status: "opening_soon",
    is_pickup_point: false,
    display_order: 4,
    is_visible: true,
  },
  {
    id: 5,
    name: "MAXVISION – Harmu",
    tagline: "Opening Soon",
    address_line: "Harmu",
    area: "Harmu",
    city: "Ranchi",
    state: "Jharkhand",
    pincode: "834002",
    phone_primary: null,
    phone_secondary: null,
    whatsapp: null,
    opening_time: "10:00:00",
    closing_time: "20:00:00",
    maps_url: null,
    embed_url: null,
    status: "opening_soon",
    is_pickup_point: false,
    display_order: 5,
    is_visible: true,
  },
];

// Helper: Format 24-hr time string "HH:MM:SS" to "10:00 AM"
const formatTime = (timeStr) => {
  if (!timeStr) return '';
  const parts = timeStr.split(':');
  if (parts.length < 2) return timeStr;
  let h = parseInt(parts[0], 10);
  const m = parts[1];
  const ampm = h >= 12 ? 'PM' : 'AM';
  h = h % 12;
  h = h ? h : 12;
  return `${h}:${m} ${ampm}`;
};

// Helper: Calculate store open/closed based on Asia/Kolkata timezone
const getStoreTimeStatus = (opening_time, closing_time) => {
  if (!opening_time || !closing_time) {
    return {
      hasTimings: false,
      isOpen: null,
      displayText: "Timings ke liye call karein"
    };
  }

  try {
    const now = new Date();
    const kolkataStr = now.toLocaleTimeString('en-US', {
      timeZone: 'Asia/Kolkata',
      hour12: false,
      hour: '2-digit',
      minute: '2-digit'
    });
    const [currH, currM] = kolkataStr.split(':').map(Number);
    const currMinutes = currH * 60 + currM;

    const [openH, openM] = opening_time.split(':').map(Number);
    const openMinutes = openH * 60 + openM;

    const [closeH, closeM] = closing_time.split(':').map(Number);
    const closeMinutes = closeH * 60 + closeM;

    const isOpen = currMinutes >= openMinutes && currMinutes < closeMinutes;
    const formatted = `${formatTime(opening_time)} – ${formatTime(closing_time)}`;
    return {
      hasTimings: true,
      isOpen,
      displayText: formatted
    };
  } catch (e) {
    return {
      hasTimings: true,
      isOpen: true,
      displayText: `${formatTime(opening_time)} – ${formatTime(closing_time)}`
    };
  }
};

// Helper: Google Maps Directions URL
const getDirectionsUrl = (store) => {
  if (store.maps_url) return store.maps_url;
  const query = `${store.name}, ${store.address_line}, ${store.area}, ${store.city || 'Ranchi'}, ${store.state || 'Jharkhand'} ${store.pincode || ''}`;
  return `https://www.google.com/maps/search/?api=1&query=${encodeURIComponent(query)}`;
};

// Helper: Google Maps Embed URL
const getEmbedUrl = (store) => {
  if (store.embed_url) return store.embed_url;
  const query = `${store.address_line}, ${store.area}, ${store.city || 'Ranchi'}, ${store.state || 'Jharkhand'} ${store.pincode || ''}`;
  return `https://www.google.com/maps?q=${encodeURIComponent(query)}&output=embed`;
};

const Stores = () => {
  const [stores, setStores] = useState(STATIC_STORES);
  const [loading, setLoading] = useState(true);
  const [searchTerm, setSearchTerm] = useState('');
  const [filterMode, setFilterMode] = useState('all'); // 'all' | 'open_now' | 'pickup'
  const [selectedStoreId, setSelectedStoreId] = useState(1);
  const [copiedStoreId, setCopiedStoreId] = useState(null);

  // Fetch from API with graceful static fallback
  useEffect(() => {
    let isMounted = true;
    const fetchStores = async () => {
      try {
        const response = await axios.get('stores/');
        if (isMounted && response.data && Array.isArray(response.data) && response.data.length > 0) {
          setStores(response.data);
          // Set first store as default selected
          setSelectedStoreId(response.data[0].id);
        }
      } catch (err) {
        console.warn("Stores API unavailable, using verified local fallback list", err);
      } finally {
        if (isMounted) setLoading(false);
      }
    };
    fetchStores();
    return () => { isMounted = false; };
  }, []);

  // Copy address to clipboard (or JustDial link for Optics World)
  const handleCopyAddress = (e, store) => {
    e.stopPropagation();
    let textToCopy = `${store.name}, ${store.address_line}, ${store.area}, ${store.city || 'Ranchi'}, ${store.state || 'Jharkhand'} - ${store.pincode || ''}`;
    if (store.name && store.name.toLowerCase().includes('optics world')) {
      textToCopy = 'https://www.justdial.com/Ranchi/Optics-World-Near-Argora-Chowk-Argora-Chowk/0651PX651-X651-200311184721-U6E5_BZDET';
    }
    if (navigator.clipboard) {
      navigator.clipboard.writeText(textToCopy);
      setCopiedStoreId(store.id);
      setTimeout(() => setCopiedStoreId(null), 2000);
    }
  };

  // Scroll to map for mobile
  const handleViewOnMapMobile = (e, store) => {
    e.stopPropagation();
    setSelectedStoreId(store.id);
    const mapEl = document.getElementById('store-map-view');
    if (mapEl) {
      mapEl.scrollIntoView({ behavior: 'smooth' });
    }
  };

  // Filtered stores
  const filteredStores = stores.filter((store) => {
    const term = searchTerm.toLowerCase().trim();
    const matchesSearch = !term || (
      (store.name && store.name.toLowerCase().includes(term)) ||
      (store.area && store.area.toLowerCase().includes(term)) ||
      (store.pincode && store.pincode.includes(term)) ||
      (store.address_line && store.address_line.toLowerCase().includes(term))
    );

    if (!matchesSearch) return false;

    if (filterMode === 'open_now') {
      if (store.status === 'opening_soon') return false;
      const timeInfo = getStoreTimeStatus(store.opening_time, store.closing_time);
      return timeInfo.hasTimings && timeInfo.isOpen;
    }

    if (filterMode === 'pickup') {
      return store.is_pickup_point;
    }

    return true;
  });

  // Calculate active and opening soon counts dynamically
  const activeCount = stores.filter(s => s.status === 'active' || s.status === 'flagship').length;
  const openingSoonCount = stores.filter(s => s.status === 'opening_soon').length;

  // Selected store for map display
  const selectedStore = stores.find(s => s.id === selectedStoreId) || stores[0] || STATIC_STORES[0];

  // Flagship store for SEO JSON-LD
  const flagshipStore = stores.find(s => s.status === 'flagship') || STATIC_STORES[0];

  return (
    <div className="min-h-screen bg-gray-50 pb-16">
      {/* 5. SEO LocalBusiness JSON-LD (Only for Flagship Store) */}
      {flagshipStore && (
        <script
          type="application/ld+json"
          dangerouslySetInnerHTML={{
            __html: JSON.stringify({
              "@context": "https://schema.org",
              "@type": "OpticalStore",
              "name": flagshipStore.name,
              "description": "Leading eyewear and optician store in Ranchi offering eyeglasses, sunglasses, and contact lenses.",
              "address": {
                "@type": "PostalAddress",
                "streetAddress": flagshipStore.address_line,
                "addressLocality": flagshipStore.city || "Ranchi",
                "addressRegion": flagshipStore.state || "Jharkhand",
                "postalCode": flagshipStore.pincode || "834001",
                "addressCountry": "IN"
              },
              "telephone": flagshipStore.phone_primary ? `+91${flagshipStore.phone_primary}` : "+917485067874",
              "openingHours": "Mo-Su 10:00-20:30",
              "priceRange": "₹₹",
              "url": window.location.href
            })
          }}
        />
      )}

      {/* Hero Banner */}
      <div className="bg-gradient-to-br from-blue-900 to-blue-700 text-white py-14 px-4 text-center">
        <motion.div
          initial={{ opacity: 0, y: -20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5 }}
          className="max-w-3xl mx-auto"
        >
          <span className="inline-block bg-white/20 text-white text-xs font-bold px-4 py-1.5 rounded-full mb-3 tracking-widest uppercase">
            Find Your Nearest Store
          </span>
          <h1 className="text-3xl md:text-5xl font-black mb-3 tracking-tight">
            MAXVISION Store Locator
          </h1>
          <p className="text-blue-100 text-base md:text-lg max-w-xl mx-auto">
            Visit our partner optical stores across Ranchi. Select any store to view live location, timings, and directions.
          </p>
          <div className="mt-5 inline-flex items-center gap-2 bg-white/10 border border-white/20 rounded-full px-5 py-2 text-sm font-semibold">
            <FaMapMarkerAlt className="text-red-400" />
            Ranchi, Jharkhand · 2500+ Happy Customers
          </div>
        </motion.div>
      </div>

      {/* Announcement: Online Orders & Store Pickup Policy */}
      <div className="bg-blue-50 border-b border-blue-100 py-3 px-4">
        <div className="max-w-6xl mx-auto flex items-center justify-center gap-2 text-xs md:text-sm font-medium text-blue-900 text-center">
          <span className="bg-blue-600 text-white text-[11px] font-bold px-2 py-0.5 rounded uppercase tracking-wide">
            Notice
          </span>
          <span>
            Online orders aur store pickup <strong>MAXVISION (Taxi Stand)</strong> se hote hain.
          </span>
        </div>
      </div>

      {/* Main Container */}
      <div className="max-w-6xl mx-auto px-4 py-8">

        {/* Controls: Search & Filter Chips */}
        <div className="bg-white rounded-2xl border border-gray-200 shadow-sm p-4 md:p-5 mb-8">
          <div className="flex flex-col md:flex-row items-stretch md:items-center justify-between gap-4">
            
            {/* Search Input */}
            <div className="relative flex-1">
              <FaSearch className="absolute left-4 top-1/2 -translate-y-1/2 text-gray-400" />
              <input
                type="text"
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
                placeholder="Area ya pincode se dhundho (e.g. Taxi Stand, Argora, 834001, 834002)..."
                className="w-full pl-11 pr-4 py-3 rounded-xl border border-gray-200 focus:border-blue-500 focus:ring-2 focus:ring-blue-100 outline-none text-sm transition-all"
              />
              {searchTerm && (
                <button
                  onClick={() => setSearchTerm('')}
                  className="absolute right-3 top-1/2 -translate-y-1/2 text-xs text-gray-400 hover:text-gray-600 bg-gray-100 hover:bg-gray-200 px-2 py-1 rounded-md"
                >
                  Clear
                </button>
              )}
            </div>

            {/* Filter Chips */}
            <div className="flex items-center gap-2 flex-wrap">
              <button
                onClick={() => setFilterMode('all')}
                className={`min-h-[44px] px-4 py-2 rounded-xl text-xs md:text-sm font-bold transition-all ${
                  filterMode === 'all'
                    ? 'bg-blue-600 text-white shadow-sm'
                    : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
                }`}
              >
                All Stores ({stores.length})
              </button>
              <button
                onClick={() => setFilterMode('open_now')}
                className={`min-h-[44px] px-4 py-2 rounded-xl text-xs md:text-sm font-bold transition-all flex items-center gap-1.5 ${
                  filterMode === 'open_now'
                    ? 'bg-emerald-600 text-white shadow-sm'
                    : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
                }`}
              >
                <span className="w-2 h-2 rounded-full bg-emerald-400 animate-pulse"></span>
                Open Now
              </button>
              <button
                onClick={() => setFilterMode('pickup')}
                className={`min-h-[44px] px-4 py-2 rounded-xl text-xs md:text-sm font-bold transition-all ${
                  filterMode === 'pickup'
                    ? 'bg-indigo-600 text-white shadow-sm'
                    : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
                }`}
              >
                Store Pickup
              </button>
            </div>
          </div>

          {/* Counts Line (Dynamic) */}
          <div className="mt-4 pt-3 border-t border-gray-100 flex items-center justify-between text-xs text-gray-500 flex-wrap gap-2">
            <div>
              <span className="font-semibold text-gray-700">{activeCount} stores active</span>
              <span> · </span>
              <span>{openingSoonCount} locations opening soon</span>
            </div>
            {searchTerm && (
              <span className="text-blue-600 font-medium">
                Matching: {filteredStores.length} {filteredStores.length === 1 ? 'store' : 'stores'}
              </span>
            )}
          </div>
        </div>

        {/* Lenskart-style Split Grid: Cards (Left) + Sticky Live Map (Right) */}
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 items-start">
          
          {/* Left Column: Store Cards List (7 Cols) */}
          <div className="lg:col-span-7 flex flex-col gap-5">
            {loading ? (
              // Loading Skeleton
              <div className="flex flex-col gap-4">
                {[1, 2, 3].map((n) => (
                  <div key={n} className="bg-white rounded-2xl border border-gray-200 p-6 animate-pulse">
                    <div className="flex items-center gap-3 mb-4">
                      <div className="w-12 h-12 bg-gray-200 rounded-full"></div>
                      <div className="space-y-2 flex-1">
                        <div className="h-4 bg-gray-200 rounded w-1/2"></div>
                        <div className="h-3 bg-gray-100 rounded w-1/4"></div>
                      </div>
                    </div>
                    <div className="h-3 bg-gray-100 rounded w-3/4 mb-2"></div>
                    <div className="h-3 bg-gray-100 rounded w-1/3 mb-4"></div>
                    <div className="h-10 bg-gray-100 rounded-xl w-full"></div>
                  </div>
                ))}
              </div>
            ) : filteredStores.length === 0 ? (
              // Empty State
              <div className="bg-white rounded-2xl border border-gray-200 p-12 text-center">
                <div className="w-16 h-16 bg-blue-50 text-blue-600 rounded-full flex items-center justify-center mx-auto mb-4 text-2xl">
                  <FaSearch />
                </div>
                <h3 className="text-lg font-bold text-gray-800 mb-1">
                  Is area mein koi store nahi mila
                </h3>
                <p className="text-sm text-gray-500 max-w-sm mx-auto mb-6">
                  Aapke search query ya filter ke mutabiq koi optical store match nahi hua. Search reset karein.
                </p>
                <button
                  onClick={() => { setSearchTerm(''); setFilterMode('all'); }}
                  className="min-h-[44px] bg-blue-600 text-white font-bold px-6 py-2.5 rounded-xl hover:bg-blue-700 transition-colors text-sm shadow-sm"
                >
                  Clear Filters
                </button>
              </div>
            ) : (
              // Store Cards
              filteredStores.map((store, index) => {
                const isSelected = store.id === selectedStoreId;
                const isOpeningSoon = store.status === 'opening_soon';
                const isFlagship = store.status === 'flagship';
                const timeInfo = getStoreTimeStatus(store.opening_time, store.closing_time);

                return (
                  <motion.div
                    key={store.id}
                    initial={{ opacity: 0, y: 15 }}
                    animate={{ opacity: 1, y: 0 }}
                    transition={{ delay: index * 0.05, duration: 0.3 }}
                    onClick={() => setSelectedStoreId(store.id)}
                    className={`
                      relative bg-white rounded-2xl border-2 p-5 md:p-6 transition-all duration-200 cursor-pointer
                      ${isSelected
                        ? 'border-blue-600 shadow-lg ring-2 ring-blue-100'
                        : 'border-gray-200 hover:border-blue-300 hover:shadow-md'
                      }
                      ${isOpeningSoon ? 'bg-gray-50/70' : 'bg-white'}
                    `}
                  >
                    {/* Header Row: Title, Tagline and Badges (NEVER OVERLAPPING) */}
                    <div className="flex items-start justify-between gap-3 mb-3">
                      <div className="flex items-center gap-3">
                        <div
                          className={`w-11 h-11 rounded-full flex items-center justify-center text-white text-lg flex-shrink-0 ${
                            isFlagship
                              ? 'bg-blue-700 shadow-sm'
                              : store.status === 'active'
                              ? 'bg-emerald-600'
                              : 'bg-gray-400'
                          }`}
                        >
                          <FaStore />
                        </div>
                        <div>
                          <div className="flex items-center gap-2 flex-wrap">
                            <h3 className="font-bold text-lg text-gray-900 leading-tight">
                              {store.name}
                            </h3>
                            {store.tagline && (
                              <span className="text-xs bg-blue-50 text-blue-700 font-semibold px-2 py-0.5 rounded-full border border-blue-100">
                                {store.tagline}
                              </span>
                            )}
                          </div>
                          <p className="text-xs text-gray-500 font-medium mt-0.5">
                            {store.area}, {store.city || 'Ranchi'}
                          </p>
                        </div>
                      </div>

                      {/* Status Badges Group */}
                      <div className="flex flex-col items-end gap-1 flex-shrink-0">
                        {isFlagship ? (
                          <span className="bg-blue-100 text-blue-800 text-[11px] font-bold px-2.5 py-0.5 rounded-full border border-blue-200">
                            Flagship
                          </span>
                        ) : store.status === 'active' ? (
                          <span className="bg-emerald-100 text-emerald-800 text-[11px] font-bold px-2.5 py-0.5 rounded-full border border-emerald-200">
                            Active
                          </span>
                        ) : (
                          <span className="bg-amber-100 text-amber-800 text-[11px] font-bold px-2.5 py-0.5 rounded-full border border-amber-200">
                            Opening Soon
                          </span>
                        )}

                        {store.is_pickup_point && (
                          <span className="bg-indigo-50 text-indigo-700 text-[10px] font-semibold px-2 py-0.5 rounded border border-indigo-200">
                            Store pickup yahan se
                          </span>
                        )}
                      </div>
                    </div>

                    {/* Address Line */}
                    <div className="flex items-start gap-2.5 text-gray-600 text-sm mb-2.5">
                      <FaMapMarkerAlt className="text-red-500 mt-1 flex-shrink-0 text-xs" />
                      <span className="leading-snug">
                        {store.address_line}, {store.area}, {store.city || 'Ranchi'} - {store.pincode}
                      </span>
                    </div>

                    {/* Timings & Open/Closed Badge */}
                    <div className="flex items-center gap-2.5 text-gray-600 text-xs md:text-sm mb-2.5 flex-wrap">
                      <FaClock className="text-blue-500 flex-shrink-0" />
                      <span>{timeInfo.displayText}</span>
                      {timeInfo.hasTimings && !isOpeningSoon && (
                        timeInfo.isOpen ? (
                          <span className="inline-flex items-center gap-1 bg-emerald-50 text-emerald-700 border border-emerald-200 font-bold px-2 py-0.5 rounded-full text-[11px]">
                            <span className="w-1.5 h-1.5 rounded-full bg-emerald-500 animate-pulse"></span>
                            Open Now
                          </span>
                        ) : (
                          <span className="inline-flex items-center gap-1 bg-gray-100 text-gray-600 border border-gray-200 font-medium px-2 py-0.5 rounded-full text-[11px]">
                            Closed
                          </span>
                        )
                      )}
                    </div>

                    {/* Contact Numbers (Plain text below timings, not linked) */}
                    {(store.phone_primary || store.phone_secondary) && (
                      <div className="flex items-center gap-2.5 text-gray-600 text-xs md:text-sm mb-3.5 flex-wrap">
                        <FaPhone className="text-blue-500 flex-shrink-0 text-xs" />
                        <span className="text-gray-700">
                          {store.phone_primary && (
                            <span>
                              Phone: <span className="font-semibold text-gray-900">{store.phone_primary}</span>
                            </span>
                          )}
                          {store.phone_primary && store.phone_secondary && (
                            <span className="mx-2 text-gray-300">|</span>
                          )}
                          {store.phone_secondary && (
                            <span>
                              Alt: <span className="font-semibold text-gray-900">{store.phone_secondary}</span>
                            </span>
                          )}
                        </span>
                      </div>
                    )}

                    {/* Action Buttons Row */}
                    <div className="pt-3 border-t border-gray-100 flex items-center gap-2 flex-wrap">
                      
                      {/* 1. Get Directions Button */}
                      {!isOpeningSoon ? (
                        <a
                          href={getDirectionsUrl(store)}
                          target="_blank"
                          rel="noopener noreferrer"
                          onClick={(e) => e.stopPropagation()}
                          className="min-h-[44px] flex-1 inline-flex items-center justify-center gap-2 bg-blue-600 text-white font-bold text-xs md:text-sm px-3.5 py-2.5 rounded-xl hover:bg-blue-700 transition-colors shadow-sm"
                        >
                          <FaDirections className="text-base" />
                          <span>Get Directions</span>
                        </a>
                      ) : (
                        <div className="min-h-[44px] flex-1 inline-flex items-center justify-center gap-1.5 bg-gray-100 text-gray-400 font-medium text-xs px-3 py-2.5 rounded-xl border border-gray-200 cursor-not-allowed">
                          <span>🔒 Location Coming Soon</span>
                        </div>
                      )}

                      {/* 2. Call Primary Phone (Hidden if empty) */}
                      {store.phone_primary && (
                        <a
                          href={`tel:${store.phone_primary}`}
                          onClick={(e) => e.stopPropagation()}
                          className="min-h-[44px] inline-flex items-center justify-center gap-1.5 bg-gray-100 text-gray-800 font-bold text-xs md:text-sm px-3 py-2.5 rounded-xl hover:bg-gray-200 transition-colors border border-gray-200"
                          title={`Call ${store.phone_primary}`}
                        >
                          <FaPhone className="text-blue-600" />
                          <span>Call</span>
                        </a>
                      )}

                      {/* 3. Secondary Phone (Hidden if empty) */}
                      {store.phone_secondary && (
                        <a
                          href={`tel:${store.phone_secondary}`}
                          onClick={(e) => e.stopPropagation()}
                          className="min-h-[44px] inline-flex items-center justify-center gap-1.5 bg-gray-100 text-gray-800 font-bold text-xs md:text-sm px-3 py-2.5 rounded-xl hover:bg-gray-200 transition-colors border border-gray-200"
                          title={`Call ${store.phone_secondary}`}
                        >
                          <FaPhone className="text-blue-600" />
                          <span className="hidden sm:inline">Alt</span>
                        </a>
                      )}

                      {/* 4. WhatsApp Button (Hidden if empty) */}
                      {store.whatsapp && (
                        <a
                          href={`https://wa.me/${store.whatsapp}?text=${encodeURIComponent(`Hello MAXVISION, I want to inquire about ${store.name} (${store.area}).`)}`}
                          target="_blank"
                          rel="noopener noreferrer"
                          onClick={(e) => e.stopPropagation()}
                          className="min-h-[44px] inline-flex items-center justify-center gap-1.5 bg-emerald-600 text-white font-bold text-xs md:text-sm px-3 py-2.5 rounded-xl hover:bg-emerald-700 transition-colors shadow-sm"
                          title="Chat on WhatsApp"
                        >
                          <FaWhatsapp className="text-base" />
                          <span className="hidden sm:inline">WhatsApp</span>
                        </a>
                      )}

                      {/* 5. Copy Address Button */}
                      <button
                        type="button"
                        onClick={(e) => handleCopyAddress(e, store)}
                        className="min-h-[44px] inline-flex items-center justify-center gap-1.5 bg-white text-gray-700 font-medium text-xs px-3 py-2.5 rounded-xl hover:bg-gray-50 border border-gray-200 transition-colors"
                        title="Copy Address"
                      >
                        {copiedStoreId === store.id ? (
                          <>
                            <FaCheck className="text-emerald-600 text-xs" />
                            <span className="text-emerald-600 font-bold">Copied</span>
                          </>
                        ) : (
                          <>
                            <FaCopy className="text-gray-500 text-xs" />
                            <span className="hidden sm:inline">Copy</span>
                          </>
                        )}
                      </button>

                      {/* 6. Mobile-only: View on Map button */}
                      <button
                        type="button"
                        onClick={(e) => handleViewOnMapMobile(e, store)}
                        className="min-h-[44px] lg:hidden inline-flex items-center justify-center gap-1 bg-blue-50 text-blue-700 font-bold text-xs px-3 py-2.5 rounded-xl hover:bg-blue-100 border border-blue-200"
                      >
                        <FaMapMarkerAlt />
                        <span>Map</span>
                      </button>
                    </div>
                  </motion.div>
                );
              })
            )}
          </div>

          {/* Right Column: Sticky Interactive Google Maps Panel (5 Cols) */}
          <div
            id="store-map-view"
            className="lg:col-span-5 lg:sticky lg:top-24 bg-white rounded-2xl border border-gray-200 shadow-md overflow-hidden flex flex-col"
          >
            {/* Map Header Card */}
            <div className="p-4 bg-gradient-to-r from-blue-900 to-blue-800 text-white flex items-center justify-between">
              <div className="flex items-center gap-2.5">
                <div className="w-8 h-8 rounded-full bg-white/20 flex items-center justify-center text-sm">
                  <FaMapMarkerAlt className="text-red-400" />
                </div>
                <div>
                  <h4 className="font-bold text-sm leading-tight">
                    {selectedStore ? selectedStore.name : 'Store Location'}
                  </h4>
                  <p className="text-[11px] text-blue-200">
                    {selectedStore ? `${selectedStore.area}, Ranchi` : 'Select a store on the left'}
                  </p>
                </div>
              </div>
              {selectedStore && selectedStore.status !== 'opening_soon' && (
                <a
                  href={getDirectionsUrl(selectedStore)}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="bg-white text-blue-900 font-bold text-xs px-3 py-1.5 rounded-lg hover:bg-blue-50 transition-colors flex items-center gap-1"
                >
                  <FaDirections />
                  <span>Open Maps</span>
                </a>
              )}
            </div>

            {/* Google Maps Iframe (Exact Store Pin) */}
            <div className="relative w-full h-[360px] md:h-[420px] bg-gray-100">
              {selectedStore && selectedStore.status !== 'opening_soon' ? (
                <iframe
                  title={`Map showing ${selectedStore.name}`}
                  src={getEmbedUrl(selectedStore)}
                  width="100%"
                  height="100%"
                  style={{ border: 0 }}
                  allowFullScreen=""
                  loading="lazy"
                  referrerPolicy="no-referrer-when-downgrade"
                  className="w-full h-full"
                ></iframe>
              ) : (
                <div className="w-full h-full flex flex-col items-center justify-center text-center p-6 text-gray-500 bg-gray-50">
                  <FaStore className="text-4xl text-gray-300 mb-2" />
                  <p className="font-bold text-gray-700 text-sm">Location Coming Soon</p>
                  <p className="text-xs text-gray-400 max-w-xs mt-1">
                    {selectedStore ? selectedStore.name : 'Selected Store'} opening soon in Ranchi. Exact Google Maps pin will be published upon launch.
                  </p>
                </div>
              )}
            </div>

            {/* Map Footer Information */}
            <div className="p-4 bg-gray-50 border-t border-gray-100 flex flex-col gap-2">
              <div className="flex items-start gap-2 text-xs text-gray-600">
                <FaMapMarkerAlt className="text-red-500 mt-0.5 flex-shrink-0" />
                <span className="leading-snug">
                  {selectedStore ? `${selectedStore.address_line}, ${selectedStore.area}, Ranchi ${selectedStore.pincode}` : ''}
                </span>
              </div>
              <div className="flex items-center justify-between text-xs text-gray-500 pt-2 border-t border-gray-200/60">
                <span>Direct Navigation & Walking Directions</span>
                <span className="text-[11px] font-semibold text-blue-600">Google Maps Verified</span>
              </div>
            </div>
          </div>

        </div>

        {/* Customer Assistance Banner */}
        <div className="mt-12 bg-white rounded-2xl border border-gray-200 shadow-sm p-6 flex flex-col md:flex-row items-center gap-4 justify-between">
          <div>
            <h3 className="font-bold text-gray-800 text-lg">Need Help Finding Us?</h3>
            <p className="text-gray-500 text-sm mt-0.5">
              Call our main store directly and we'll guide you straight to the showroom.
            </p>
          </div>
          <div className="flex gap-3 flex-wrap">
            <a
              href="tel:7485067874"
              className="min-h-[44px] flex items-center gap-2 bg-blue-600 text-white font-bold px-5 py-2.5 rounded-xl hover:bg-blue-700 transition-colors shadow-sm"
            >
              <FaPhone /> 7485067874
            </a>
            <a
              href="tel:7033353140"
              className="min-h-[44px] flex items-center gap-2 bg-emerald-600 text-white font-bold px-5 py-2.5 rounded-xl hover:bg-emerald-700 transition-colors shadow-sm"
            >
              <FaPhone /> 7033353140
            </a>
          </div>
        </div>

      </div>
    </div>
  );
};

export default Stores;
