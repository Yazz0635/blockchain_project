// --- CONFIGURATION ---
const ALCHEMY_URL = "https://eth-mainnet.g.alchemy.com/v2/hzkeNen9RG9Rmgzh8QJqJ"; // Add your key
const CONFIDENCE_THRESHOLD = 0.90;

// --- UI ELEMENT REFERENCES ---
const statusEl = document.getElementById('status');
const latestBlockEl = document.getElementById('latest-block');
const txScannedEl = document.getElementById('tx-scanned');
const alertsCountEl = document.getElementById('alerts-count');
const alertsLogEl = document.getElementById('alerts-log');
const flaggedWalletsEl = document.getElementById('flagged-wallets');
const canvasEl = document.getElementById('txCanvas');
const canvasCtx = canvasEl ? canvasEl.getContext('2d') : null;
const emptyAlertRow = document.getElementById('empty-alert-row');

// --- STATE MANAGEMENT ---
let txScanned = 0;
let alertsCount = 0;
let flaggedWallets = new Set();
let particles = [];
let lastProcessedBlock = 0;

// --- CORE FUNCTIONS ---
async function analyzeTransaction(tx) {
    try {
        const value_ether = parseInt(tx.value, 16) / 1e18;
        if (value_ether === 0) return; 

        const receiptResponse = await fetch(ALCHEMY_URL, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ jsonrpc: '2.0', id: 1, method: 'eth_getTransactionReceipt', params: [tx.hash] })
        });
        const receiptData = await receiptResponse.json();
        const receipt = receiptData.result;
        if (!receipt || !receipt.effectiveGasPrice) return;

        const fee_ether = (parseInt(receipt.gasUsed, 16) * parseInt(receipt.effectiveGasPrice, 16)) / 1e18;
        const features = { value_ether, fee_ether };
        
        const backendResponse = await fetch('/predict', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(features)
        });

        if (!backendResponse.ok) {
            console.error(`Backend error for tx ${tx.hash}: ${backendResponse.status}`);
            return;
        }

        const result = await backendResponse.json();
        
        txScanned++;
        updateUI(tx.hash, tx.from, tx.to, result.prediction, result.confidence);

    } catch (error) {
        // console.error("Error in analyzeTransaction:", error);
    }
}

function updateUI(txHash, from, to, prediction, confidence) {
    const isHighConfidenceAlert = prediction === 1 && confidence > CONFIDENCE_THRESHOLD;
    
    updateStats();
    if (canvasCtx) addParticle(isHighConfidenceAlert);

    if (isHighConfidenceAlert) {
        alertsCount++;
        updateStats(); // Update stats again to show new alert count
        addAlertEntry(txHash, confidence);
        updateFlaggedWalletsList(from, to);
    }
}

async function mainLoop() {
    try {
        const blockNumResponse = await fetch(ALCHEMY_URL, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ jsonrpc: '2.0', id: 1, method: 'eth_blockNumber', params: [] })
        });
        const blockNumData = await blockNumResponse.json();
        const latestBlockNum = parseInt(blockNumData.result, 16);

        if (lastProcessedBlock === 0) {
            lastProcessedBlock = latestBlockNum;
            statusEl.textContent = 'Connected';
            statusEl.classList.replace('text-red-500', 'text-green-500'); 
            statusEl.classList.remove('animate-pulse'); // Stop the pulse
        }

        if (latestBlockNum > lastProcessedBlock) {
            latestBlockEl.textContent = `#${latestBlockNum}`;
            const blockResponse = await fetch(ALCHEMY_URL, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ jsonrpc: '2.0', id: 1, method: 'eth_getBlockByNumber', params: [`0x${latestBlockNum.toString(16)}`, true] })
            });
            const blockData = await blockResponse.json();
            const block = blockData.result;
            
            if (block && block.transactions) {
                 for (const tx of block.transactions) {
                     await analyzeTransaction(tx);
                 }
            }
            lastProcessedBlock = latestBlockNum;
        }
    } catch (error) {
        // console.error("Error in mainLoop:", error);
        statusEl.textContent = 'Error';
        statusEl.classList.replace('text-green-500', 'text-red-500');
    }
    setTimeout(mainLoop, 15000); 
}

// --- UI HELPER FUNCTIONS ---
function updateStats() {
    txScannedEl.textContent = txScanned;
    alertsCountEl.textContent = alertsCount;
}

function addAlertEntry(txHash, confidence) {
    if (emptyAlertRow) {
        emptyAlertRow.style.display = 'none';
    }

    const row = document.createElement('tr');
    row.className = 'bg-brand-error/10 border-b border-brand-surface hover:bg-brand-error/20 transition-colors duration-150 cursor-pointer'; 
    
    row.onclick = () => {
        window.open(`https://etherscan.io/tx/${txHash}`, '_blank');
    };

    row.innerHTML = `
        <td class="p-2 font-mono text-brand-primary">${txHash.substring(0, 15)}...</td>
        <td class="p-2 text-brand-error font-semibold">${(confidence * 100).toFixed(2)}%</td>
    `;
    alertsLogEl.prepend(row);
}

function copyWallet(button, address) {
    navigator.clipboard.writeText(address).then(() => {
        const originalIcon = button.innerHTML;
        button.innerHTML = 'Copied!';
        button.disabled = true;
        setTimeout(() => {
            button.innerHTML = originalIcon;
            button.disabled = false;
        }, 1500);
    }, (err) => {
        console.error('Could not copy text: ', err);
    });
}

// === THIS IS THE FULLY UPDATED FUNCTION ===
function updateFlaggedWalletsList(from, to) {
    // UPDATED: Now accepts a 'tag'
    const createWalletEntry = (address, tag) => {
        // We now check a composite key of address + tag to prevent duplicates
        const entryKey = `${address}-${tag}`;
        if (address && !flaggedWallets.has(entryKey)) {
            flaggedWallets.add(entryKey);
            
            const li = document.createElement('li');
            li.className = 'flex justify-between items-center group py-1'; 
            
            // Set tag color based on role
            const tagColor = tag === 'From (Sender)' 
                ? 'bg-brand-error/20 text-brand-error' 
                : 'bg-brand-secondary/20 text-brand-secondary';

            // UPDATED: Added a 'tag' with styling and truncated the address
            li.innerHTML = `
                <div class="flex items-center space-x-2 overflow-hidden">
                    <span class="text-xs px-2 py-0.5 rounded-full font-medium ${tagColor}">${tag}</span>
                    <a href="https://etherscan.io/address/${address}" target="_blank" class="text-sm text-brand-subtle hover:text-brand-primary font-mono truncate">${address.substring(0, 12)}...${address.substring(address.length - 8)}</a>
                </div>
                <button onclick="copyWallet(this, '${address}')" class="ml-2 p-1 rounded-md text-brand-subtle opacity-0 group-hover:opacity-100 transition-opacity hover:bg-brand-surface hover:text-brand-primary flex-shrink-0">
                    <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="1.5" stroke="currentColor" class="w-4 h-4">
                        <path stroke-linecap="round" stroke-linejoin="round" d="M15.75 17.25v3.375c0 .621-.504 1.125-1.125 1.125h-9.75a1.125 1.125 0 0 1-1.125-1.125V7.875c0-.621.504-1.125 1.125-1.125H6.75a9.06 9.06 0 0 1 1.5.124m7.5 10.376h3.375c.621 0 1.125-.504 1.125-1.125V11.25c0-4.438-3.41-8.12-7.747-8.12-3.001 0-5.592 1.58-6.997 3.903m12.744 3.903-3.375 3.375" />
                    </svg>
                </button>
            `;
            flaggedWalletsEl.prepend(li);
        }
    };

    // UPDATED: Pass the tags
    createWalletEntry(from, 'From (Sender)');
    createWalletEntry(to, 'To (Receiver)');
}

// --- CANVAS LOGIC ---
function addParticle(isAlert) {
    if (!canvasEl) return;
    particles.push({
        x: Math.random() * canvasEl.width,
        y: canvasEl.height,
        size: isAlert ? 3 : 1.5,
        speedY: -1 - Math.random() * 2,
        color: isAlert ? `rgba(207, 102, 121, ${0.5 + Math.random() * 0.5})` : `rgba(3, 218, 198, ${0.3 + Math.random() * 0.4})`,
        life: 1
    });
}

function animateCanvas() {
    if (canvasCtx) {
        canvasCtx.clearRect(0, 0, canvasEl.width, canvasEl.height);
        particles = particles.filter(p => {
            p.y += p.speedY;
            p.life -= 0.01;
            if (p.life <= 0) return false;
            canvasCtx.beginPath();
            canvasCtx.arc(p.x, p.y, p.size, 0, Math.PI * 2);
            canvasCtx.fillStyle = p.color;
            canvasCtx.globalAlpha = p.life;
            canvasCtx.fill();
            canvasCtx.globalAlpha = 1;
            return p.y > 0;
        });
    }
    requestAnimationFrame(animateCanvas);
}


// --- NAVIGATION AND INITIALIZATION ---
document.addEventListener('DOMContentLoaded', () => {
    
    const navLinks = document.querySelectorAll('.nav-link');
    const pages = document.querySelectorAll('.page');
    
    navLinks.forEach(link => {
        link.addEventListener('click', (e) => {
            e.preventDefault();
            const pageId = link.getAttribute('data-page');
            
            pages.forEach(page => {
                const isActive = (page.id === pageId);
                page.classList.toggle('active', isActive);
                page.classList.toggle('hidden', !isActive);
            });
            
            navLinks.forEach(nav => {
                nav.classList.toggle('active', nav === link);
            });
            
            if (pageId === 'live-canvas' && canvasEl) {
                if (canvasEl.parentElement) {
                    canvasEl.width = canvasEl.parentElement.clientWidth;
                    canvasEl.height = canvasEl.parentElement.clientHeight;
                }
            }
        });
    });

    // Initialization
    mainLoop();
    if(canvasCtx) animateCanvas();
});