(() => {
  'use strict';

  const CONFIG = {
    apiEndpoint: '/chat/stream',
    timeoutMs: 90000,
    maxChars: 4000,
    userInitials: 'AJ',
    assistantName: 'NEXORA',
    modelName: 'Ultra 3.1'
  };

  const loadingMessages = [
    'Initialising intelligence layer...',
    'Syncing memory and context...',
    'Calibrating neural pathways...',
    'Connecting to live data streams...',
    'Ready.'
  ];

  const quickPrompts = {
    code: 'Help me write a TypeScript function that ',
    search: 'Search the web for the latest information about ',
    images: 'Analyze this image and describe ',
    documents: "I've uploaded a document. Please summarize ",
    brainstorm: "Let's brainstorm ideas for "
  };

  const state = {
    messages: [],
    isSending: false,
    webEnabled: true,
    lastUserMessage: '',
    activeController: null,
    particleFrame: 0,
    particlesRunning: false,
    recognition: null,
    isRecording: false
  };

  const $ = (selector, root = document) => root.querySelector(selector);
  const $$ = (selector, root = document) => Array.from(root.querySelectorAll(selector));
  const byId = id => document.getElementById(id);

  let els = {};

  function init() {
    els = {
      loadingOverlay: byId('loadingOverlay'),
      loadingBar: byId('loadingBar'),
      loadingStatus: byId('loadingStatus'),
      particleCanvas: byId('particleCanvas'),
      heroWelcome: byId('heroWelcome'),
      contentScroll: byId('contentScroll'),
      chatArea: byId('chatBox') || byId('chatArea'),
      typingIndicator: byId('typingIndicator'),
      chatForm: byId('chatForm'),
      mainInput: byId('mainInput'),
      sendBtn: byId('sendBtn'),
      charCount: byId('charCount'),
      sidebar: byId('sidebar'),
      sidebarToggle: byId('sidebarToggle'),
      mobileMenuBtn: byId('mobileMenuBtn'),
      sidebarScrim: byId('sidebarScrim'),
      inputZone: $('.input-zone'),
      webSearchToggle: byId('webSearchToggle'),
      attachmentInput: byId('attachmentInput'),
      toastRegion: byId('toastRegion'),
      voiceBtn: byId('voiceBtn')
    };

    runLoader();
    initParticles();
    initCounters();
    bindEvents();
    hideTypingIndicator();
    syncWebToggle();
    autoResizeInput();
    updateComposerState();
  }

  function bindEvents() {
    document.addEventListener('click', handleDocumentClick);
    document.addEventListener('keydown', handleGlobalKeydown);

    if (els.chatForm) {
      els.chatForm.addEventListener('submit', event => {
        event.preventDefault();
        sendCurrentMessage();
      });
    }
    if (els.sendBtn) {
  els.sendBtn.addEventListener("click", event => {
    event.preventDefault();

    if (state.isSending && state.activeController) {
      state.activeController.abort();
      hideTypingIndicator();
      setSendingState(false);
      showToast("Response stopped.", "success");
      return;
    }
        sendCurrentMessage();
    });
    }
    if (els.mainInput) {
      els.mainInput.addEventListener('input', () => {
        autoResizeInput();
        updateComposerState();
      });

      els.mainInput.addEventListener('keydown', handleInputKeydown);
    }

    if (els.attachmentInput) {
      els.attachmentInput.addEventListener('change', handleAttachmentSelection);
    }
    if (els.webSearchToggle) {
        els.webSearchToggle.addEventListener("click", () => {
            state.webEnabled = !state.webEnabled;
            syncWebToggle();
        });
    }
  }

  function runLoader() {
    const steps = [
      { target: 20, delay: 150 },
      { target: 45, delay: 450 },
      { target: 70, delay: 850 },
      { target: 88, delay: 1250 },
      { target: 100, delay: 1650 }
    ];

    steps.forEach(({ target, delay }) => {
      window.setTimeout(() => {
        updateLoader(target);
        if (target === 100) window.setTimeout(finishLoader, 350);
      }, delay);
    });
  }

  function updateLoader(progress) {
    const step = Math.floor((progress / 100) * (loadingMessages.length - 1));

    if (els.loadingBar) {
      els.loadingBar.style.width = `${progress}%`;
    }

    if (els.loadingStatus && loadingMessages[step]) {
      els.loadingStatus.textContent = loadingMessages[step];
    }
  }

  function finishLoader() {
    if (!els.loadingOverlay) return;

    els.loadingOverlay.classList.add('hidden');
    els.loadingOverlay.setAttribute('aria-hidden', 'true');
    window.setTimeout(() => els.loadingOverlay?.remove(), 600);
  }

  function initParticles() {
    const canvas = els.particleCanvas;
    if (!canvas) return;

    const context = canvas.getContext('2d');
    if (!context) return;

    const colors = ['rgba(59,130,246,', 'rgba(139,92,246,', 'rgba(34,211,238,'];
    const particleCount = window.matchMedia('(prefers-reduced-motion: reduce)').matches ? 16 : 55;

    const resize = () => {
      canvas.width = window.innerWidth;
      canvas.height = window.innerHeight;
    };

    const createParticle = initial => ({
      x: Math.random() * canvas.width,
      y: initial ? Math.random() * canvas.height : canvas.height + 10,
      size: Math.random() * 1.8 + 0.4,
      speedX: (Math.random() - 0.5) * 0.25,
      speedY: -(Math.random() * 0.4 + 0.1),
      color: colors[Math.floor(Math.random() * colors.length)],
      alpha: Math.random() * 0.35 + 0.05,
      decay: Math.random() * 0.0008 + 0.0002
    });

    const resetParticle = particle => {
      Object.assign(particle, createParticle(false));
    };

    const particles = Array.from({ length: particleCount }, () => createParticle(true));

    const draw = () => {
      context.clearRect(0, 0, canvas.width, canvas.height);

      particles.forEach(particle => {
        particle.x += particle.speedX;
        particle.y += particle.speedY;
        particle.alpha -= particle.decay;

        if (particle.alpha <= 0 || particle.y < -10) {
          resetParticle(particle);
        }

        context.beginPath();
        context.arc(particle.x, particle.y, particle.size, 0, Math.PI * 2);
        context.fillStyle = `${particle.color}${particle.alpha})`;
        context.fill();
      });

      if (state.particlesRunning) {
        state.particleFrame = window.requestAnimationFrame(draw);
      }
    };

    const start = () => {
      if (state.particlesRunning) return;
      state.particlesRunning = true;
      state.particleFrame = window.requestAnimationFrame(draw);
    };

    const stop = () => {
      state.particlesRunning = false;
      window.cancelAnimationFrame(state.particleFrame);
    };

    resize();
    window.addEventListener('resize', resize, { passive: true });
    document.addEventListener('visibilitychange', () => {
      if (document.hidden) stop();
      else start();
    });

    start();
  }

  function initCounters() {
    const counters = $$('.counter');
    if (!counters.length) return;

    const animateCounter = element => {
      if (element.dataset.animated === 'true') return;

      const target = Number.parseInt(element.dataset.target || '0', 10);
      const duration = 1400;
      const startTime = performance.now();
      element.dataset.animated = 'true';

      const step = now => {
        const progress = Math.min((now - startTime) / duration, 1);
        const eased = 1 - Math.pow(1 - progress, 3);
        element.textContent = Math.round(eased * target).toLocaleString();

        if (progress < 1) {
          window.requestAnimationFrame(step);
        }
      };

      window.requestAnimationFrame(step);
    };

    if (!('IntersectionObserver' in window) || !els.heroWelcome) {
      counters.forEach(animateCounter);
      return;
    }

    const observer = new IntersectionObserver(entries => {
      entries.forEach(entry => {
        if (!entry.isIntersecting) return;
        $$('.counter', entry.target).forEach(animateCounter);
        observer.unobserve(entry.target);
      });
    }, { threshold: 0.2 });

    observer.observe(els.heroWelcome);
  }

  function handleDocumentClick(event) {
    const codeCopyButton = event.target.closest('.code-copy-btn');
    if (codeCopyButton) {
      copyCodeBlock(codeCopyButton);
      return;
    }

    const messageActionButton = event.target.closest('[data-message-action]');
    if (messageActionButton) {
      handleMessageAction(messageActionButton);
      return;
    }

    const reactionButton = event.target.closest('.msg-reaction-btn');
    if (reactionButton) {
      handleReaction(reactionButton);
      return;
    }

    const quickAction = event.target.closest('.action-card');
    if (quickAction) {
      handleQuickAction(quickAction);
      return;
    }

    const clicked = event.target.closest('button, a, .sidebar-scrim');
    if (!clicked) return;

    if (clicked.matches('.new-chat-btn')) {
      startNewChat();
      return;
    }

    if (clicked === els.sidebarToggle) {
      toggleSidebarCollapse();
      return;
    }

    if (clicked === els.mobileMenuBtn) {
      toggleMobileSidebar();
      return;
    }

    if (clicked === els.sidebarScrim) {
      closeMobileSidebar();
      return;
    }

    if (clicked.matches('.nav-link')) {
      event.preventDefault();
      handleNavigation(clicked);
      return;
    }

    if (clicked.matches('.recent-link')) {
      event.preventDefault();
      handleRecentChat(clicked);
      return;
    }

    if (clicked.matches('.view-all-btn')) {
      showToast('TODO: connect this button to the Flask conversation history view.');
      return;
    }

    if (clicked.matches('.model-selector')) {
      const expanded = clicked.getAttribute('aria-expanded') === 'true';
      clicked.setAttribute('aria-expanded', String(!expanded));
      showToast('TODO: connect the model picker to backend model selection.');
      return;
    }

    if (clicked.matches('.profile-btn')) {
      showToast('TODO: connect this button to the profile/account menu.');
      return;
    }

    const action = clicked.dataset.action;
    if (action) {
      handleToolbarAction(action);
    }
  }

  function handleGlobalKeydown(event) {
    const isNewChatShortcut = (event.metaKey || event.ctrlKey) && event.key.toLowerCase() === 'n';
    if (!isNewChatShortcut) return;

    event.preventDefault();
    startNewChat();
  }

  function handleInputKeydown(event) {
    if (event.key !== 'Enter' || event.shiftKey || event.isComposing) return;

    event.preventDefault();
    if (els.chatForm?.requestSubmit) {
      els.chatForm.requestSubmit();
    } else {
      sendCurrentMessage();
    }
  }

  function handleQuickAction(card) {
    const prompt = quickPrompts[card.dataset.action];
    if (!prompt) return;

    setInputValue(prompt);
    hideHero();
    showToast('Prompt loaded. Add the details and press Enter to send.', 'success');
  }

  function handleToolbarAction(action) {
    if (action === 'attach') {
      els.attachmentInput?.click();
      return;
    }

    if (action === 'emoji') {
      insertAtCursor('✨');
      showToast('Emoji inserted.', 'success');
      return;
    }

    if (action === 'web-toggle') {
      state.webEnabled = !state.webEnabled;
      syncWebToggle();
      showToast(state.webEnabled
        ? 'Web context enabled. TODO: backend can consume this when /chat supports web mode.'
        : 'Web context disabled for this conversation.');
      return;
    }

    if (action === 'voice') {
      toggleVoiceInput();
    }
  }

  function handleAttachmentSelection() {
    const files = Array.from(els.attachmentInput?.files || []);
    if (!files.length) return;

    const names = files.map(file => file.name).join(', ');
    insertAtCursor(`Attached file(s): ${names}\n\n`);
    showToast('TODO: selected files are noted in the prompt. Add a Flask upload endpoint to send file bytes.', 'success');
    els.attachmentInput.value = '';
  }

  function handleNavigation(link) {
    $$('.nav-item').forEach(item => item.classList.remove('active'));
    $$('.nav-link').forEach(navLink => navLink.removeAttribute('aria-current'));

    const item = link.closest('.nav-item');
    item?.classList.add('active');
    link.setAttribute('aria-current', 'page');

    const label = $('.nav-label', link)?.textContent?.trim() || 'Navigation';
    closeMobileSidebar();

    if (label === 'Home') {
      revealHero();
      scrollToTop();
      return;
    }

    if (label === 'Web Search') {
      state.webEnabled = true;
      syncWebToggle();
      setInputValue('Search the web for ');
      showToast('Web prompt loaded. TODO: backend web search integration still needs server support.');
      return;
    }

    showToast(`TODO: connect ${label} navigation to its Flask route or panel.`);
  }

  function handleRecentChat(link) {
    const title = $('.recent-title', link)?.textContent?.trim() || 'this conversation';
    setInputValue(`Continue the conversation about "${title}": `);
    hideHero();
    closeMobileSidebar();
    showToast('TODO: load full recent chat history from Flask storage.');
  }

  async function sendCurrentMessage() {
    if (!els.mainInput || state.isSending) return;

    const message = els.mainInput.value.trim();
    if (!message) {
      showEmptyMessageWarning();
      return;
    }

    hideHero();
    appendUserMessage(message);
    state.lastUserMessage = message;
    clearComposer();

    await requestAssistantResponse(message);
  }

  async function requestAssistantResponse(message, replaceGroup = null) {
  setSendingState(true);
  showTypingIndicator();

  let group = replaceGroup;

  try {
    if (!group) {
      group = createMessageGroup("assistant");
      group.dataset.sourceMessage = message;
      appendMessageGroup(group);
    }

    const bubble = $(".message-bubble", group);

    if (bubble) {
      bubble.innerHTML = "";
    }

    hideTypingIndicator();

    let targetText = "";
    let visibleText = "";
    let typingTimer = null;

    const startTyping = () => {
      if (typingTimer) return;

      typingTimer = setInterval(() => {
        if (visibleText.length >= targetText.length) {
          clearInterval(typingTimer);
          typingTimer = null;
          return;
        }

        let step = 2;

        if (targetText.length - visibleText.length > 300) {
          step = 8;
        } else if (targetText.length - visibleText.length > 120) {
          step = 5;
        }

        visibleText = targetText.slice(0, visibleText.length + step);

        if (bubble) {
          bubble.innerHTML = renderMarkdown(visibleText);
          group.dataset.rawText = visibleText;
          scrollToBottom();
        }
      }, 18);
    };

    const reply = await postChat(message, fullText => {
      targetText = fullText;
      startTyping();
    });

    targetText = reply;

    await new Promise(resolve => {
      const wait = setInterval(() => {
        if (visibleText.length >= targetText.length) {
          clearInterval(wait);
          resolve();
        }
      }, 30);
    });

    if (bubble) {
      bubble.innerHTML = renderMarkdown(reply);
    }

    group.dataset.rawText = reply;
    group.dataset.sourceMessage = message;

  } catch (error) {
    const friendly = getFriendlyError(error);
    hideTypingIndicator();

    if (!group) {
      appendAssistantMessage(friendly.markdown, {
        sourceMessage: message,
        isError: true
      });
    } else {
      updateAssistantMessage(group, friendly.markdown, message, true);
    }

    showToast(friendly.toast, "error");

  } finally {
    setSendingState(false);
  }
}
  async function postChat(message, onToken) {
  const controller = new AbortController();
  const timeoutId = window.setTimeout(() => controller.abort(), CONFIG.timeoutMs);
  state.activeController = controller;

  try {
    const response = await fetch(CONFIG.apiEndpoint, {
      method: "POST",
      headers: {
        "Accept": "text/plain",
        "Content-Type": "application/json"
      },
     body: JSON.stringify({message: message,web_enabled: state.webEnabled}),
      signal: controller.signal
    });

    if (!response.ok) {
      const errorText = await response.text();
      throw new Error(errorText || `HTTP ${response.status}`);
    }

    const reader = response.body.getReader();
    const decoder = new TextDecoder("utf-8");

    let fullText = "";

    while (true) {
      const { value, done } = await reader.read();

      if (done) break;

      const chunk = decoder.decode(value, { stream: true });
      fullText += chunk;

      if (typeof onToken === "function") {
        onToken(fullText);
      }
    }

    return fullText;

  } finally {
    window.clearTimeout(timeoutId);
    if (state.activeController === controller) {
      state.activeController = null;
    }
  }
}

  async function readResponseBody(response) {
    const contentType = response.headers.get('content-type') || '';
    if (contentType.includes('application/json')) {
      return response.json().catch(() => ({}));
    }

    return response.text().catch(() => '');
  }

  function createApiError(response, payload) {
    const error = new Error(extractErrorText(payload) || `The server returned HTTP ${response.status}.`);
    error.status = response.status;
    error.payload = payload;
    return error;
  }

  function extractAssistantText(payload) {
    if (typeof payload === 'string') {
      const text = payload.trim();
      if (text) return text;
    }

    if (!payload || typeof payload !== 'object') {
      throw new Error('The server returned an empty response.');
    }

    if (payload.success === false || payload.error) {
      throw new Error(extractErrorText(payload) || 'The server reported an error.');
    }

    const candidates = [
      payload.response,
      payload.reply,
      payload.answer,
      payload.content,
      payload.message,
      payload.text,
      payload.data?.response,
      payload.data?.reply,
      payload.data?.answer,
      payload.data?.content,
      payload.data?.message,
      payload.choices?.[0]?.message?.content,
      payload.choices?.[0]?.text
    ];

    const found = candidates.find(value => typeof value === 'string' && value.trim());
    if (!found) {
      throw new Error('The server response did not include a readable assistant message.');
    }

    return found.trim();
  }

  function extractErrorText(payload) {
    if (typeof payload === 'string') return payload.trim();
    if (!payload || typeof payload !== 'object') return '';

    return [
      payload.error,
      payload.detail,
      payload.message,
      payload.description,
      payload.data?.error,
      payload.data?.message
    ].find(value => typeof value === 'string' && value.trim()) || '';
  }

  function getFriendlyError(error) {
    if (error.name === 'AbortError') {
      return {
        toast: 'The request timed out. Please try again.',
        markdown: '**Request timed out**\n\nThe Flask `/chat` endpoint did not respond within 30 seconds. Please try again.'
      };
    }

    if (error instanceof TypeError) {
      return {
        toast: 'Network error while contacting Flask.',
        markdown: '**Network error**\n\nNEXORA could not reach the Flask `/chat` endpoint. Check that the server is running and accepting POST requests.'
      };
    }

    const status = error.status ? `HTTP ${error.status}` : 'API error';
    const message = error.message || 'Something went wrong.';

    return {
      toast: `${status}: ${message}`,
      markdown: `**${status}**\n\n${message}`
    };
  }

  function appendUserMessage(text) {
    const group = createMessageGroup('user');
    $('.message-bubble', group).innerHTML = renderPlainText(text);
    group.dataset.rawText = text;

    appendMessageGroup(group);
    rememberMessage({ role: 'user', text, element: group });
  }

  function appendAssistantMessage(markdown, options = {}) {
    const group = createMessageGroup('assistant', options);
    typeAssistantMessage(group, markdown);
    group.dataset.rawText = markdown;
    group.dataset.sourceMessage = options.sourceMessage || state.lastUserMessage || '';

    appendMessageGroup(group);
    rememberMessage({
      role: options.isError ? 'error' : 'assistant',
      text: markdown,
      sourceMessage: group.dataset.sourceMessage,
      element: group
    });

    return group;
  }
  function typeAssistantMessage(group, markdown) {
  const bubble = $('.message-bubble', group);
  if (!bubble) return;

  bubble.innerHTML = "";

  let index = 0;
  const speed = 12;

  function type() {
    index++;

    const partialText = markdown.slice(0, index);
    bubble.innerHTML = renderMarkdown(partialText);

    scrollToBottom();

    if (index < markdown.length) {
      setTimeout(type, speed);
    }
  }

  type();
}

  function updateAssistantMessage(group, markdown, sourceMessage, isError = false) {
    group.classList.toggle('message-error', isError);
    group.dataset.rawText = markdown;
    group.dataset.sourceMessage = sourceMessage || '';

    const bubble = $('.message-bubble', group);
    if (bubble) {
        typeAssistantMessage(group, markdown);    }

    const modelTag = $('.message-model-tag', group);
    if (modelTag) {
      modelTag.textContent = isError ? 'Error' : CONFIG.modelName;
    }

    scrollToBottom();
  }

  function createMessageGroup(role, options = {}) {
    const isUser = role === 'user';
    const group = document.createElement('div');
    group.className = `message-group ${isUser ? 'message-user' : 'message-ai'}${options.isError ? ' message-error' : ''}`;
    group.dataset.messageId = window.crypto?.randomUUID?.() || String(Date.now());

    const avatar = isUser
      ? `<div class="message-avatar user-avatar" aria-label="You"><span>${escapeHtml(CONFIG.userInitials)}</span></div>`
      : `<div class="message-avatar ai-avatar" aria-hidden="true">
          <div class="ai-avatar-inner">
            <svg aria-hidden="true" focusable="false"><use href="#icon-ai-avatar"></use></svg>
            <div class="ai-avatar-ring"></div>
          </div>
        </div>`;

    const meta = isUser
      ? `<div class="message-meta"><span class="message-time">${getCurrentTime()}</span><span class="message-sender">You</span></div>`
      : `<div class="message-meta"><span class="message-sender">${CONFIG.assistantName}</span><span class="message-model-tag">${options.isError ? 'Error' : CONFIG.modelName}</span><span class="message-time">${getCurrentTime()}</span></div>`;

    group.innerHTML = `
      ${avatar}
      <div class="message-content-wrap">
        ${meta}
        <div class="message-bubble ${isUser ? 'user-bubble' : 'ai-bubble'}"></div>
        ${createMessageActions(isUser ? 'user' : 'assistant')}
      </div>
    `;

    return group;
  }

  function createMessageActions(role) {
    const copyButton = `
      <button type="button" class="msg-action-btn" data-message-action="copy" aria-label="Copy message">
        <svg aria-hidden="true" focusable="false"><use href="#icon-copy"></use></svg>
        <span>Copy</span>
      </button>
    `;

    if (role === 'user') {
      return `<div class="message-actions">${copyButton}</div>`;
    }

    return `
      <div class="message-actions">
        ${copyButton}
        <button type="button" class="msg-action-btn" data-message-action="regenerate" aria-label="Regenerate response">
          <svg aria-hidden="true" focusable="false"><use href="#icon-regenerate"></use></svg>
          <span>Regenerate</span>
        </button>
        <div class="msg-reaction-group" aria-label="Rate this response">
          <button type="button" class="msg-reaction-btn" data-reaction="like" aria-label="Like response" aria-pressed="false">
            <svg viewBox="0 0 16 16" fill="none" aria-hidden="true" focusable="false">
              <path d="M5.5 7V14M2.5 7H5.5L7.5 2.5C7.8 1.8 8.8 2 8.8 2.8V6H12.3C13.1 6 13.7 6.7 13.5 7.5L12.7 12.5C12.5 13.4 11.8 14 10.9 14H5.5" stroke="currentColor" stroke-width="1.2" stroke-linecap="round" stroke-linejoin="round" />
            </svg>
          </button>
          <button type="button" class="msg-reaction-btn" data-reaction="dislike" aria-label="Dislike response" aria-pressed="false">
            <svg viewBox="0 0 16 16" fill="none" aria-hidden="true" focusable="false">
              <path d="M10.5 9V2M13.5 9H10.5L8.5 13.5C8.2 14.2 7.2 14 7.2 13.2V10H3.7C2.9 10 2.3 9.3 2.5 8.5L3.3 3.5C3.5 2.6 4.2 2 5.1 2H10.5" stroke="currentColor" stroke-width="1.2" stroke-linecap="round" stroke-linejoin="round" />
            </svg>
          </button>
        </div>
      </div>
    `;
  }

  function appendMessageGroup(group) {
    if (!els.chatArea) return;

    els.chatArea.insertBefore(group, els.typingIndicator || null);
    scrollToBottom();
  }

  function rememberMessage(message) {
    state.messages.push({
      id: message.element?.dataset.messageId || String(state.messages.length + 1),
      role: message.role,
      text: message.text,
      sourceMessage: message.sourceMessage || '',
      createdAt: new Date().toISOString()
    });
  }

  function handleMessageAction(button) {
    const action = button.dataset.messageAction;
    const group = button.closest('.message-group');
    if (!group) return;

    if (action === 'copy') {
      copyMessage(group, button);
      return;
    }

    if (action === 'regenerate') {
      regenerateMessage(group, button);
    }
  }

  async function copyMessage(group, button) {
    const text = group.dataset.rawText || $('.message-bubble', group)?.textContent?.trim() || '';
    if (!text) {
      showToast('Nothing to copy.', 'error');
      return;
    }

    const copied = await writeClipboard(text);
    if (copied) {
      flashButtonLabel(button, 'Copied!', 'Copy');
      showToast('Message copied.', 'success');
    } else {
      showToast('Clipboard permission was blocked.', 'error');
    }
  }

  async function regenerateMessage(group, button) {
    const source = group.dataset.sourceMessage || state.lastUserMessage;
    if (!source) {
      showToast('No previous prompt is available to regenerate.', 'error');
      return;
    }

    button.disabled = true;
    flashButtonLabel(button, 'Regenerating...', 'Regenerate', 900);
    await requestAssistantResponse(source, group);
    button.disabled = false;
  }

  function handleReaction(button) {
    const group = button.closest('.msg-reaction-group');
    if (!group) return;

    const wasPressed = button.getAttribute('aria-pressed') === 'true';
    $$('.msg-reaction-btn', group).forEach(item => {
      item.classList.remove('active');
      item.setAttribute('aria-pressed', 'false');
    });

    if (!wasPressed) {
      button.classList.add('active');
      button.setAttribute('aria-pressed', 'true');
      showToast(`Feedback saved: ${button.dataset.reaction}.`, 'success');
    }
  }

  async function copyCodeBlock(button) {
    const code = button.closest('.code-block')?.querySelector('code')?.textContent || '';
    if (!code) {
      showToast('No code was found in this block.', 'error');
      return;
    }

    const copied = await writeClipboard(code);
    if (copied) {
      flashButtonLabel(button, 'Copied!', 'Copy');
      button.classList.add('is-success');
      window.setTimeout(() => button.classList.remove('is-success'), 1400);
    } else {
      showToast('Clipboard permission was blocked.', 'error');
    }
  }

  function renderPlainText(text) {
    return `<p>${escapeHtml(text).replace(/\n/g, '<br>')}</p>`;
  }

  function renderMarkdown(markdown) {
    const source = String(markdown || '').replace(/\r\n/g, '\n');
    const parts = [];
    const fencePattern = /```([a-zA-Z0-9_+#.-]*)?\n([\s\S]*?)```/g;
    let cursor = 0;
    let match;

    while ((match = fencePattern.exec(source)) !== null) {
      if (match.index > cursor) {
        parts.push(renderMarkdownText(source.slice(cursor, match.index)));
      }

      parts.push(renderCodeBlock(match[2], match[1] || 'text'));
      cursor = match.index + match[0].length;
    }

    if (cursor < source.length) {
      parts.push(renderMarkdownText(source.slice(cursor)));
    }

    return parts.join('').trim() || '<p>No response content returned.</p>';
  }

  function renderMarkdownText(text) {
    const lines = text.replace(/\n{3,}/g, '\n\n').split('\n');
    const html = [];

    for (let index = 0; index < lines.length; index += 1) {
      const line = lines[index];

      if (!line.trim()) continue;

      const heading = /^(#{1,4})\s+(.+)$/.exec(line);
      if (heading) {
        const level = heading[1].length + 1;
        html.push(`<h${level}>${formatInline(heading[2])}</h${level}>`);
        continue;
      }

      if (/^\s*[-*]\s+/.test(line)) {
        const items = [];
        while (index < lines.length && /^\s*[-*]\s+/.test(lines[index])) {
          items.push(`<li>${formatInline(lines[index].replace(/^\s*[-*]\s+/, ''))}</li>`);
          index += 1;
        }
        index -= 1;
        html.push(`<ul>${items.join('')}</ul>`);
        continue;
      }

      if (/^\s*\d+\.\s+/.test(line)) {
        const items = [];
        while (index < lines.length && /^\s*\d+\.\s+/.test(lines[index])) {
          items.push(`<li>${formatInline(lines[index].replace(/^\s*\d+\.\s+/, ''))}</li>`);
          index += 1;
        }
        index -= 1;
        html.push(`<ol>${items.join('')}</ol>`);
        continue;
      }

      if (/^\s*>\s?/.test(line)) {
        const quoteLines = [];
        while (index < lines.length && /^\s*>\s?/.test(lines[index])) {
          quoteLines.push(lines[index].replace(/^\s*>\s?/, ''));
          index += 1;
        }
        index -= 1;
        html.push(`<blockquote>${formatInline(quoteLines.join('\n')).replace(/\n/g, '<br>')}</blockquote>`);
        continue;
      }

      const paragraph = [line];
      while (index + 1 < lines.length && lines[index + 1].trim() && !isSpecialMarkdownLine(lines[index + 1])) {
        index += 1;
        paragraph.push(lines[index]);
      }
      html.push(`<p>${formatInline(paragraph.join('\n')).replace(/\n/g, '<br>')}</p>`);
    }

    return html.join('');
  }

  function isSpecialMarkdownLine(line) {
    return /^(#{1,4})\s+/.test(line)
      || /^\s*[-*]\s+/.test(line)
      || /^\s*\d+\.\s+/.test(line)
      || /^\s*>\s?/.test(line);
  }

  function renderCodeBlock(code, language) {
    const safeLanguage = escapeHtml(language || 'text').toUpperCase();
    const safeCode = escapeHtml(code.replace(/\n$/, ''));

    return `
      <div class="code-block">
        <div class="code-header">
          <span class="code-lang">${safeLanguage}</span>
          <button type="button" class="code-copy-btn" aria-label="Copy code">
            <svg aria-hidden="true" focusable="false"><use href="#icon-copy-sm"></use></svg>
            <span>Copy</span>
          </button>
        </div>
        <pre class="code-content"><code>${safeCode}</code></pre>
      </div>
    `;
  }

  function formatInline(rawText) {
    let text = escapeHtml(String(rawText));
    const codeTokens = [];

    text = text.replace(/`([^`]+)`/g, (_, code) => {
      const token = `@@INLINE_CODE_${codeTokens.length}@@`;
      codeTokens.push(`<code>${code}</code>`);
      return token;
    });

    text = text.replace(/\[([^\]]+)\]\((https?:\/\/[^\s)]+)\)/g, (_, label, url) => {
      const safeUrl = sanitizeUrl(url);
      return safeUrl
        ? `<a href="${escapeHtml(safeUrl)}" target="_blank" rel="noopener noreferrer">${label}</a>`
        : label;
    });

    text = text
      .replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>')
      .replace(/__([^_]+)__/g, '<strong>$1</strong>')
      .replace(/\*([^*]+)\*/g, '<em>$1</em>')
      .replace(/_([^_]+)_/g, '<em>$1</em>');

    codeTokens.forEach((code, index) => {
      text = text.replace(`@@INLINE_CODE_${index}@@`, code);
    });

    return text;
  }

  function sanitizeUrl(url) {
    try {
      const parsed = new URL(url.replace(/&amp;/g, '&'));
      return ['http:', 'https:'].includes(parsed.protocol) ? parsed.href : '';
    } catch {
      return '';
    }
  }

    function setSendingState(isSending) {
    state.isSending = isSending;

    if (els.sendBtn) {
        els.sendBtn.disabled = false;
        els.sendBtn.classList.toggle("is-loading", isSending);
        els.sendBtn.setAttribute("aria-busy", String(isSending));
        els.sendBtn.setAttribute("aria-label", isSending ? "Stop response" : "Send message");

        if (isSending) {
        els.sendBtn.innerHTML = `
            <svg viewBox="0 0 24 24" width="22" height="22" fill="currentColor" aria-hidden="true">
            <rect x="7" y="7" width="10" height="10" rx="2"></rect>
            </svg>
        `;
        } else {
        els.sendBtn.innerHTML = `
            <svg class="send-icon" viewBox="0 0 20 20" fill="none" aria-hidden="true">
            <path d="M17 10L3 10M17 10L11 4M17 10L11 16"
                stroke="currentColor"
                stroke-width="2"
                stroke-linecap="round"
                stroke-linejoin="round" />
            </svg>
            <div class="send-ring" aria-hidden="true"></div>
        `;
        updateComposerState();
        }
    }

    if (els.mainInput) {
        els.mainInput.setAttribute("aria-busy", String(isSending));
    }
    }

  function updateComposerState() {
    const value = els.mainInput?.value || '';
    const length = value.length;
    const isEmpty = !value.trim();

    if (els.charCount) {
      els.charCount.textContent = `${length} / ${CONFIG.maxChars}`;
      els.charCount.style.color = length > CONFIG.maxChars * 0.95 ? 'var(--warning)' : '';
    }

    if (els.sendBtn) {
      els.sendBtn.disabled = state.isSending || isEmpty || length > CONFIG.maxChars;
    }
  }

  function autoResizeInput() {
    if (!els.mainInput) return;

    els.mainInput.style.height = 'auto';
    els.mainInput.style.height = `${Math.min(els.mainInput.scrollHeight, 200)}px`;
  }

  function setInputValue(value) {
    if (!els.mainInput) return;

    els.mainInput.value = value;
    els.mainInput.focus();
    els.mainInput.setSelectionRange(value.length, value.length);
    autoResizeInput();
    updateComposerState();
  }

  function insertAtCursor(text) {
    if (!els.mainInput) return;

    const input = els.mainInput;
    const start = input.selectionStart ?? input.value.length;
    const end = input.selectionEnd ?? input.value.length;
    const next = `${input.value.slice(0, start)}${text}${input.value.slice(end)}`.slice(0, CONFIG.maxChars);

    input.value = next;
    const cursor = Math.min(start + text.length, CONFIG.maxChars);
    input.focus();
    input.setSelectionRange(cursor, cursor);
    autoResizeInput();
    updateComposerState();
  }

  function clearComposer() {
    if (!els.mainInput) return;

    els.mainInput.value = '';
    autoResizeInput();
    updateComposerState();
  }

  function showEmptyMessageWarning() {
    const wrap = $('.input-field-wrap');
    wrap?.classList.add('is-invalid');
    window.setTimeout(() => wrap?.classList.remove('is-invalid'), 700);
    showToast('Type a message before sending.', 'error');
    els.mainInput?.focus();
  }

  function showTypingIndicator() {
    if (!els.typingIndicator) return;

    els.typingIndicator.style.display = 'flex';
    scrollToBottom();
  }

  function hideTypingIndicator() {
    if (els.typingIndicator) {
      els.typingIndicator.style.display = 'none';
    }
  }

  function hideHero() {
    if (!els.heroWelcome || els.heroWelcome.dataset.hidden === 'true') return;

    els.heroWelcome.dataset.hidden = 'true';
    els.heroWelcome.style.transition = 'opacity 0.3s, transform 0.4s';
    els.heroWelcome.style.opacity = '0';
    els.heroWelcome.style.transform = 'translateY(-12px)';
    els.heroWelcome.setAttribute('aria-hidden', 'true');
    window.setTimeout(() => {
      if (els.heroWelcome?.dataset.hidden === 'true') {
        els.heroWelcome.style.display = 'none';
      }
    }, 380);
  }

  function revealHero() {
    if (!els.heroWelcome) return;

    els.heroWelcome.dataset.hidden = 'false';
    els.heroWelcome.style.display = '';
    els.heroWelcome.style.opacity = '1';
    els.heroWelcome.style.transform = 'translateY(0)';
    els.heroWelcome.removeAttribute('aria-hidden');
  }

  function scrollToBottom() {
    if (!els.contentScroll) return;

    window.requestAnimationFrame(() => {
      els.contentScroll.scrollTo({ top: els.contentScroll.scrollHeight, behavior: 'smooth' });
    });
  }

  function scrollToTop() {
    els.contentScroll?.scrollTo({ top: 0, behavior: 'smooth' });
  }

  function startNewChat() {
    state.messages = [];
    state.lastUserMessage = '';

    if (state.activeController) {
      state.activeController.abort();
      state.activeController = null;
    }

    if (els.chatArea) {
      Array.from(els.chatArea.children).forEach(child => {
        if (child !== els.typingIndicator) child.remove();
      });
    }

    hideTypingIndicator();
    clearComposer();
    revealHero();
    scrollToTop();
    setSendingState(false);
    showToast('New conversation started.', 'success');

    fetch("/new-chat", {
    method: "POST"
    }).catch(() => {
    showToast("Frontend chat cleared. Backend memory could not be cleared.", "error");
    });
  }

  function toggleSidebarCollapse() {
    if (!els.sidebar || !els.sidebarToggle) return;

    const collapsed = !els.sidebar.classList.contains('is-collapsed');
    els.sidebar.classList.toggle('is-collapsed', collapsed);
    document.body.classList.toggle('sidebar-collapsed', collapsed);
    els.sidebarToggle.setAttribute('aria-expanded', String(!collapsed));

    const icon = $('.collapse-icon', els.sidebarToggle);
    if (icon) {
      icon.textContent = collapsed ? '▶' : '◀';
    }
  }

  function toggleMobileSidebar() {
    const open = !els.sidebar?.classList.contains('mobile-open');
    setMobileSidebar(open);
  }

  function closeMobileSidebar() {
    setMobileSidebar(false);
  }

  function setMobileSidebar(open) {
    if (!els.sidebar || !els.mobileMenuBtn) return;

    els.sidebar.classList.toggle('mobile-open', open);
    els.mobileMenuBtn.setAttribute('aria-expanded', String(open));
    els.mobileMenuBtn.setAttribute('aria-label', open ? 'Close sidebar menu' : 'Open sidebar menu');

    if (els.sidebarScrim) {
      els.sidebarScrim.hidden = !open;
    }
  }

  function syncWebToggle() {
    if (!els.webSearchToggle) return;

    els.webSearchToggle.classList.toggle(
        "toolbar-btn-active",
        state.webEnabled
    );

    els.webSearchToggle.setAttribute(
        "aria-pressed",
        state.webEnabled
    );

    const label = els.webSearchToggle.querySelector("span");

    if (label) {
        label.textContent = state.webEnabled
            ? "Live Web ON"
            : "Live Web OFF";
    }
}

  function toggleVoiceInput() {
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SpeechRecognition) {
      showToast('TODO: voice input needs browser speech recognition support or a Flask transcription endpoint.', 'error');
      return;
    }

    if (!state.recognition) {
      state.recognition = new SpeechRecognition();
      state.recognition.continuous = false;
      state.recognition.interimResults = false;
      state.recognition.lang = document.documentElement.lang || 'en-US';

      state.recognition.addEventListener('result', event => {
        const transcript = Array.from(event.results)
          .map(result => result[0]?.transcript || '')
          .join(' ')
          .trim();

        if (transcript) {
          insertAtCursor(transcript);
          showToast('Voice transcript inserted.', 'success');
        }
      });

      state.recognition.addEventListener('end', () => {
        state.isRecording = false;
        els.voiceBtn?.classList.remove('is-recording');
        els.voiceBtn?.setAttribute('aria-label', 'Start voice input');
      });

      state.recognition.addEventListener('error', () => {
        showToast('Voice input was unavailable. TODO: add server-side transcription fallback.', 'error');
      });
    }

    if (state.isRecording) {
      state.recognition.stop();
      return;
    }

    try {
      state.isRecording = true;
      els.voiceBtn?.classList.add('is-recording');
      els.voiceBtn?.setAttribute('aria-label', 'Stop voice input');
      state.recognition.start();
    } catch {
      state.isRecording = false;
      els.voiceBtn?.classList.remove('is-recording');
      els.voiceBtn?.setAttribute('aria-label', 'Start voice input');
      showToast('Voice input could not start. TODO: add server-side transcription fallback.', 'error');
    }
  }

  function showToast(message, type = 'info') {
    if (!els.toastRegion) return;

    const toast = document.createElement('div');
    toast.className = `toast toast-${type}`;
    toast.textContent = message;
    els.toastRegion.appendChild(toast);

    window.setTimeout(() => {
      toast.classList.add('is-hiding');
      window.setTimeout(() => toast.remove(), 220);
    }, 3200);
  }

  function flashButtonLabel(button, temporaryText, originalText, duration = 1300) {
    const label = $('span', button);
    if (!label) return;

    label.textContent = temporaryText;
    button.classList.add('is-success');
    window.setTimeout(() => {
      label.textContent = originalText;
      button.classList.remove('is-success');
    }, duration);
  }

  async function writeClipboard(text) {
    if (navigator.clipboard?.writeText) {
      try {
        await navigator.clipboard.writeText(text);
        return true;
      } catch {
        return fallbackCopy(text);
      }
    }

    return fallbackCopy(text);
  }

  function fallbackCopy(text) {
    const textarea = document.createElement('textarea');
    textarea.value = text;
    textarea.setAttribute('readonly', '');
    textarea.style.position = 'fixed';
    textarea.style.top = '-9999px';
    document.body.appendChild(textarea);
    textarea.select();

    let success = false;
    try {
      success = document.execCommand('copy');
    } catch {
      success = false;
    }

    textarea.remove();
    return success;
  }

  function getCurrentTime() {
    return new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
  }

  function escapeHtml(value) {
    return String(value)
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;')
      .replace(/'/g, '&#039;');
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init, { once: true });
  } else {
    init();
  }
})();
