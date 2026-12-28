// The web's names an engine the app is served to lacks: not to be used
// before a check for them. Made, not written — `node scripts/old-phones.mjs`
// — from MDN's browser-compat-data 8.1.14 and the compiler's own lib: a
// name is here when the compiler would take it and Chrome 93 (Android's web
// view and the browser) or iOS 15.4 does not have it. The floor is `target`
// in vite.config.ts; move both together.
//
// Each list: what is missing («Chrome 98»: not before it; «no Android web
// view»: in the browser, not in the web view a Mini App runs in), and the
// names under it, a space between them.
//
// `names`: globals. `pairs`: a member of a global, the two said together.
// `members`: a member by its name alone, where no engine has that name on
// anything else. `events`: what `addEventListener` would wait for in vain.
// `attributes`: what an element takes and does nothing by. `made`: what
// `new` cannot make there. `owned`: a member whose name is a common
// word, or is some other object's too — told by whose it is, the owner and
// the member said together: the lint asks the compiler for the owner's type
// (eslint.old-phones.rule.js).
//
// Looked at: the page's own objects and what a page of forms and lists
// reaches for. Not: sound, video, 3D, payments, devices, workers — the way
// to them is through a global said here.

export const floor = { chrome: "93", ios: "15.4" };

export const names = {
  "Chrome 94": "VideoColorSpace",
  "Chrome 94, iOS 16.4":
    "EncodedVideoChunk VideoDecoder VideoEncoder VideoFrame",
  "Chrome 94, iOS 26": "AudioData AudioDecoder AudioEncoder EncodedAudioChunk",
  "Chrome 94, iOS 27.3": "ImageDecoder ImageTrack ImageTrackList",
  "Chrome 94, no iOS":
    "Scheduler scheduler TaskController TaskPriorityChangeEvent TaskSignal",
  "Chrome 95": "reportError",
  "Chrome 95, iOS 26": "URLPattern",
  "Chrome 97, iOS 26.4":
    "WebTransport WebTransportBidirectionalStream WebTransportDatagramDuplexStream WebTransportError",
  "Chrome 98": "structuredClone",
  "Chrome 99": "CSSLayerBlockRule CSSLayerStatementRule",
  "Chrome 100, iOS 16.4": "CSSMathClamp",
  "Chrome 101": "CSSFontPaletteValuesRule",
  "Chrome 102, iOS 26.2":
    "NavigateEvent Navigation navigation NavigationCurrentEntryChangeEvent NavigationDestination NavigationHistoryEntry NavigationTransition",
  "Chrome 105, iOS 16": "CSSContainerRule",
  "Chrome 105, iOS 17.2": "Highlight HighlightRegistry",
  "Chrome 108, iOS 18":
    "ContentVisibilityAutoStateChangeEvent MediaSourceHandle",
  "Chrome 109":
    "FileSystemDirectoryHandle FileSystemFileHandle FileSystemHandle MathMLElement",
  "Chrome 109, iOS 26": "FileSystemWritableFileStream",
  "Chrome 111, iOS 16.2": "CSSFontFeatureValuesRule",
  "Chrome 111, iOS 18": "ViewTransition",
  "Chrome 114, iOS 17": "ToggleEvent",
  "Chrome 115, iOS 26": "ScrollTimeline ViewTimeline",
  "Chrome 117, iOS 17.5": "CSSStartingStyleRule",
  "Chrome 118, iOS 17.4": "CSSScopeRule",
  "Chrome 121, iOS 26":
    "GPU GPUAdapter GPUAdapterInfo GPUBindGroup GPUBindGroupLayout GPUBuffer GPUCanvasContext GPUCommandBuffer GPUCommandEncoder GPUCompilationInfo GPUCompilationMessage GPUComputePassEncoder GPUComputePipeline GPUDevice GPUDeviceLostInfo GPUExternalTexture GPUInternalError GPUOutOfMemoryError GPUPipelineError GPUPipelineLayout GPUQuerySet GPUQueue GPURenderBundle GPURenderBundleEncoder GPURenderPassEncoder GPURenderPipeline GPUSampler GPUShaderModule GPUSupportedFeatures GPUSupportedLimits GPUTexture GPUTextureView GPUUncapturedErrorEvent GPUValidationError WGSLLanguageFeatures",
  "Chrome 121, iOS 27.3": "GPUError",
  "Chrome 123, iOS 18.2": "PageRevealEvent",
  "Chrome 123, iOS 26.2": "NavigationActivation",
  "Chrome 124, iOS 18.2": "PageSwapEvent",
  "Chrome 125, iOS 18.2": "ViewTransitionTypeSet",
  "Chrome 125, iOS 26": "CSSPositionTryDescriptors CSSPositionTryRule",
  "Chrome 126, iOS 18.2": "CSSViewTransitionRule",
  "Chrome 128, iOS 26.2": "CaretPosition",
  "Chrome 130, iOS 18.2": "CSSNestedDeclarations",
  "Chrome 135, iOS 26.2": "CommandEvent",
  "Chrome 136":
    "PaymentMethodChangeEvent PaymentRequest PaymentRequestUpdateEvent PaymentResponse",
  "Chrome 139": "SpeechRecognitionErrorEvent SpeechRecognitionEvent",
  "Chrome 141": "RTCRtpScriptTransform",
  "Chrome 141, iOS 27.3": "NavigationPrecommitController",
  "Chrome 146, no iOS": "Sanitizer",
  "Chrome 148, iOS 16": "SharedWorker",
  "iOS 16.4":
    "CompressionStream CSSImageValue CSSKeywordValue CSSMathInvert CSSMathMax CSSMathMin CSSMathNegate CSSMathProduct CSSMathSum CSSMathValue CSSMatrixComponent CSSNumericArray CSSNumericValue CSSPerspective CSSPropertyRule CSSRotate CSSScale CSSSkew CSSSkewX CSSSkewY CSSStyleValue CSSTransformComponent CSSTransformValue CSSTranslate CSSUnitValue CSSUnparsedValue CSSVariableReferenceValue DecompressionStream ElementInternals OffscreenCanvas OffscreenCanvasRenderingContext2D PerformanceServerTiming ReportingObserver ScreenOrientation StylePropertyMap StylePropertyMapReadOnly UserActivation WakeLock WakeLockSentinel",
  "iOS 17": "CSSCounterStyleRule",
  "iOS 17.4": "CustomStateSet",
  "iOS 18.4":
    "CookieChangeEvent CookieStore cookieStore FragmentDirective ImageCapture",
  "iOS 26.2": "EventCounts LargestContentfulPaint PerformanceEventTiming",
  "iOS 26.4":
    "ReadableByteStreamController ReadableStreamBYOBReader ReadableStreamBYOBRequest",
  "iOS 27.3": "originAgentCluster",
  "no Android web view":
    "AuthenticatorAssertionResponse AuthenticatorAttestationResponse AuthenticatorResponse MediaMetadata MediaSession PictureInPictureWindow RemotePlayback SpeechSynthesis speechSynthesis SpeechSynthesisErrorEvent SpeechSynthesisEvent SpeechSynthesisUtterance SpeechSynthesisVoice",
  "no Android web view, iOS 16":
    "Permissions PermissionStatus PictureInPictureEvent",
  "no Android web view, no iOS": "NavigatorLogin",
  "no Android web view, no iOS web view":
    "DigitalCredential Notification PushManager PushSubscription PushSubscriptionOptions",
  "no Chrome": "VTTRegion",
  "no Chrome, iOS 26": "CSSPageDescriptors CSSStyleProperties",
  "no iOS":
    "cancelIdleCallback CookieStoreManager FontFaceSetLoadEvent GamepadHapticActuator IdleDeadline MIDIAccess MIDIConnectionEvent MIDIInput MIDIInputMap MIDIMessageEvent MIDIOutput MIDIOutputMap MIDIPort requestIdleCallback",
  "no iOS web view":
    "ServiceWorkerContainer ServiceWorkerRegistration SourceBuffer",
};

export const pairs = {
  "Chrome 94, iOS 16.4": "navigator.pdfViewerEnabled",
  "Chrome 96, iOS 16": "HTMLScriptElement.supports",
  "Chrome 99": "Intl.supportedValuesOf",
  "Chrome 102, iOS 26.2":
    "globalThis.navigation self.navigation window.navigation",
  "Chrome 103, iOS 16": "AbortSignal.timeout",
  "Chrome 105, iOS 16.4": "CSS.cqb CSS.cqh CSS.cqi CSS.cqmax CSS.cqmin CSS.cqw",
  "Chrome 105, iOS 17": "Response.json",
  "Chrome 105, iOS 17.2": "CSS.highlights",
  "Chrome 108, iOS 16.4":
    "CSS.dvb CSS.dvh CSS.dvi CSS.dvmax CSS.dvmin CSS.dvw CSS.lvb CSS.lvh CSS.lvi CSS.lvmax CSS.lvmin CSS.lvw CSS.svb CSS.svh CSS.svi CSS.svmax CSS.svmin CSS.svw CSS.vb CSS.vi",
  "Chrome 108, iOS 18": "MediaSource.canConstructInDedicatedWorker",
  "Chrome 111, iOS 18": "document.startViewTransition",
  "Chrome 116, iOS 17.4": "AbortSignal.any",
  "Chrome 118, iOS 16.4": "CSS.ic CSS.lh CSS.rlh",
  "Chrome 118, iOS 17.2": "CSS.cap CSS.rcap CSS.rch CSS.rex CSS.ric",
  "Chrome 120": "document.hasStorageAccess",
  "Chrome 120, iOS 17": "URL.canParse",
  "Chrome 121, iOS 18.4": "ClipboardItem.supports",
  "Chrome 121, iOS 26": "navigator.gpu",
  "Chrome 124, iOS 17.4": "Document.parseHTMLUnsafe",
  "Chrome 126, iOS 18": "URL.parse",
  "Chrome 128, iOS 26.2": "document.caretPositionFromPoint",
  "Chrome 129, iOS 18.4":
    "PublicKeyCredential.parseCreationOptionsFromJSON PublicKeyCredential.parseRequestOptionsFromJSON",
  "Chrome 131, iOS 16": "PublicKeyCredential.isConditionalMediationAvailable",
  "Chrome 132, iOS 26":
    "PublicKeyCredential.signalAllAcceptedCredentials PublicKeyCredential.signalCurrentUserDetails PublicKeyCredential.signalUnknownCredential",
  "Chrome 133, iOS 17.4": "PublicKeyCredential.getClientCapabilities",
  "Chrome 133, no iOS": "document.moveBefore",
  "Chrome 142, iOS 26.2": "document.activeViewTransition",
  "Chrome 144, iOS 26.2": "performance.interactionCount",
  "Chrome 144, no iOS": "document.exitPointerLock document.pointerLockElement",
  "Chrome 146, iOS 26": "document.customElementRegistry",
  "iOS 16.4":
    "CSS.ch CSS.cm CSS.deg CSS.dpcm CSS.dpi CSS.dppx CSS.em CSS.ex CSS.fr CSS.grad CSS.Hz CSS.kHz CSS.mm CSS.ms CSS.number CSS.pc CSS.percent CSS.pt CSS.px CSS.Q CSS.rad CSS.registerProperty CSS.rem CSS.s CSS.turn CSS.vh CSS.vmax CSS.vmin CSS.vw document.adoptedStyleSheets document.fullscreenElement navigator.userActivation navigator.wakeLock screen.orientation",
  "iOS 18.4":
    "document.fragmentDirective globalThis.cookieStore self.cookieStore window.cookieStore",
  "iOS 26.2": "performance.eventCounts",
  "iOS 27.3":
    "globalThis.originAgentCluster self.originAgentCluster window.originAgentCluster",
  "no Android web view":
    "document.exitPictureInPicture document.pictureInPictureElement document.pictureInPictureEnabled document.requestStorageAccess globalThis.speechSynthesis navigator.canShare navigator.mediaSession navigator.share self.speechSynthesis window.speechSynthesis",
  "no Android web view, iOS 16": "navigator.permissions",
  "no Android web view, no iOS": "navigator.login",
  "no Chrome, no iOS": "navigator.registerProtocolHandler",
  "no Chrome, no iOS web view": "navigator.setAppBadge",
  "no iOS":
    "globalThis.cancelIdleCallback globalThis.requestIdleCallback navigator.requestMIDIAccess navigator.vibrate self.cancelIdleCallback self.requestIdleCallback window.cancelIdleCallback window.requestIdleCallback",
  "no iOS web view":
    "document.exitFullscreen document.fullscreenEnabled MediaSource.isTypeSupported navigator.clearAppBadge navigator.serviceWorker",
};

export const members = {
  "Chrome 100": "throwIfAborted",
  "Chrome 102": "ariaInvalid",
  "Chrome 102, iOS 15.5": "inert",
  "Chrome 102, iOS 17.2": "fetchPriority",
  "Chrome 105": "pictureInPictureElement",
  "Chrome 105, iOS 17.4": "checkVisibility",
  "Chrome 107, iOS 18": "ariaBrailleLabel ariaBrailleRoleDescription",
  "Chrome 111, iOS 16.4": "shadowRootMode",
  "Chrome 113, iOS 17": "getSetCookie",
  "Chrome 114, iOS 17":
    "hidePopover popover popoverTargetAction popoverTargetElement showPopover togglePopover",
  "Chrome 120, iOS 26": "scrollMargin",
  "Chrome 121, no iOS; Chrome 99, iOS 16": "showPicker",
  "Chrome 123, iOS 18": "shadowRootDelegatesFocus",
  "Chrome 124, iOS 17.4": "clonable setHTMLUnsafe",
  "Chrome 124, iOS 18": "shadowRootClonable writingSuggestions",
  "Chrome 125, iOS 18": "getHTML serializable shadowRootSerializable",
  "Chrome 128, iOS 26.2": "ariaColIndexText ariaRowIndexText",
  "Chrome 128, iOS 26.4": "currentCSSZoom",
  "Chrome 128, no iOS": "persistentDeviceId",
  "Chrome 133, iOS 26.2": "overallProgress",
  "Chrome 133, no iOS": "moveBefore",
  "Chrome 134, iOS 18.4": "requestClose",
  "Chrome 134, iOS 27.3": "closedBy",
  "Chrome 135, iOS 16.4":
    "ariaActiveDescendantElement ariaControlsElements ariaDescribedByElements ariaDetailsElements ariaErrorMessageElements ariaFlowToElements ariaLabelledByElements",
  "Chrome 135, iOS 26.2": "commandForElement",
  "Chrome 137, iOS 17": "getComposedRanges",
  "Chrome 140, no iOS": "variationSettings",
  "Chrome 144, iOS 17": "movementX movementY",
  "Chrome 144, no iOS": "pointerLockElement requestPointerLock",
  "Chrome 146, iOS 26": "customElementRegistry shadowRootCustomElementRegistry",
  "Chrome 153": "autocorrect",
  "iOS 16": "composite requestSubmit",
  "iOS 16.4":
    "adoptedStyleSheets attachInternals attributeStyleMap computedStyleMap fullscreenElement replaceSync slotAssignment transferControlToOffscreen",
  "iOS 17": "removeRange",
  "iOS 17.2": "imageSizes imageSrcset",
  "iOS 17.4": "ariaDescription",
  "iOS 18.2":
    "altitudeAngle azimuthAngle getCoalescedEvents getPredictedEvents",
  "iOS 27.3": "ascentOverride descentOverride lineGapOverride",
  "no Android web view": "webkitEntries",
  "no Chrome": "accessKeyLabel presentationStyle",
  "no Chrome, iOS 16.4": "ariaOwnsElements iterationComposite",
  "no iOS": "devicePixelContentBoxSize",
  "no iOS web view": "requestFullscreen",
};

export const events = {
  "Chrome 99, no iOS": "contextlost contextrestored",
  "Chrome 102, iOS 26.2": "beforematch",
  "Chrome 108, iOS 18": "contentvisibilityautostatechange",
  "Chrome 108, no iOS": "prerenderingchange",
  "Chrome 114, iOS 17": "beforetoggle",
  "Chrome 114, no iOS": "scrollend",
  "Chrome 123, iOS 18.2": "pagereveal",
  "Chrome 124, iOS 18.2": "pageswap",
  "Chrome 129, no iOS": "scrollsnapchange scrollsnapchanging",
  "Chrome 135, iOS 26.2": "command",
  "Chrome 144, no iOS": "pointerlockchange pointerlockerror",
  "Chrome 151, no iOS": "stream",
  "Chrome 153, no iOS": "track",
  "Chrome 158, no iOS": "installresult",
  "iOS 18.2": "auxclick",
  "no Android web view, no iOS":
    "beforexrselect clipboardchange location promptaction promptdismiss validationstatuschange",
  "no iOS":
    "appinstalled beforeinstallprompt beforeunload contextmenu deviceorientationabsolute freeze pointerrawupdate resume selectstart wheel",
  "no iOS web view": "fullscreenchange fullscreenerror",
};

export const attributes = {
  "Chrome 102, iOS 15.5": "inert",
  "Chrome 114, iOS 17": "popover",
};

// React's names for those events.
export const reactEvents = {
  onScrollEnd: "scrollend",
  onBeforeToggle: "beforetoggle",
};

export const made = {
  "iOS 16.4": "CSSStyleSheet",
};

export const owned = {
  "Chrome 98": "AbortSignal.reason",
  "Chrome 103": "Element.role",
  "Chrome 105": "Request.body",
  "Chrome 105, iOS 18.2":
    "HTMLLinkElement.blocking HTMLScriptElement.blocking HTMLStyleElement.blocking",
  "Chrome 108": "HTMLFormElement.rel HTMLFormElement.relList",
  "Chrome 109": "StorageManager.getDirectory",
  "Chrome 113, iOS 17": "URLSearchParams.size",
  "Chrome 120, iOS 17.2": "HTMLDetailsElement.name",
  "Chrome 124, iOS 27": "ReadableStream.values",
  "Chrome 132, iOS 18": "Request.bytes Response.bytes",
  "Chrome 135, iOS 26.2": "HTMLButtonElement.command",
  "Chrome 137, iOS 17": "Selection.direction",
  "Chrome 144, iOS 18": "Blob.bytes",
  "iOS 16.4":
    "CSSStyleSheet.replace HTMLIFrameElement.loading HTMLSlotElement.assign InputEvent.isComposing",
  "iOS 17": "StorageManager.estimate",
};

// The language's own newer methods. The compiler's ES2022 keeps them out of
// the app's code, and the lint has no need of them; nothing keeps them out
// of a library's, and the built files are read for these and for all the
// above (e2e/start.spec.ts). With a point before it: by its name, on
// anything.
export const language = {
  "Chrome 97": ".findLast .findLastIndex",
  "Chrome 99": "Intl.supportedValuesOf",
  "Chrome 106": ".selectRange",
  "Chrome 110, iOS 16": ".toReversed .toSorted .toSpliced",
  "Chrome 111, iOS 16.4": ".isWellFormed .maxByteLength .toWellFormed",
  "Chrome 112, iOS 17": ".unicodeSets",
  "Chrome 114, iOS 17.4": ".transferToFixedLength",
  "Chrome 114, iOS 18.4": ".isRawJSON .rawJSON",
  "Chrome 117, iOS 17.4": "Map.groupBy Object.groupBy",
  "Chrome 119, iOS 17.4": "Promise.withResolvers",
  "Chrome 121, iOS 16.4": "Array.fromAsync",
  "Chrome 122, iOS 17":
    ".isDisjointFrom .isSubsetOf .isSupersetOf .symmetricDifference",
  "Chrome 122, iOS 18.4": ".toArray Iterator.from",
  "Chrome 125, iOS 27.3": "Symbol.dispose",
  "Chrome 127, iOS 27.3": "Symbol.asyncDispose",
  "Chrome 128, iOS 18.2": ".firstDayOfWeek Promise.try",
  "Chrome 129, iOS 16.4": "Intl.DurationFormat",
  "Chrome 130, iOS 17":
    ".getCalendars .getCollations .getHourCycles .getNumberingSystems .getTextInfo .getTimeZones .getWeekInfo",
  "Chrome 134, iOS 18.4": "Error.isError",
  "Chrome 135, iOS 18.2": ".getFloat16 .setFloat16 Math.f16round",
  "Chrome 136, iOS 18.2": "RegExp.escape",
  "Chrome 144, iOS 27.3": ".toTemporalInstant",
  "Chrome 145, iOS 26.2": ".getOrInsert .getOrInsertComputed",
  "Chrome 147, iOS 26.2": ".sumPrecise",
  "Chrome 153, iOS 27.3": ".zipKeyed",
  "iOS 17.2": ".captureStackTrace",
  "no Chrome, no iOS": ".allKeyed .allSettledKeyed .isPromise",
};
