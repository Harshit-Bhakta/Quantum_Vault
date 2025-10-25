import hre from "hardhat";

async function main() {
    console.log("🚀 Starting DataVault deployment...");

    // Get the contract factory
    const DataVault = await hre.ethers.getContractFactory("DataVault");

    console.log("📝 Deploying DataVault contract...");

    // Deploy the contract
    const dataVault = await DataVault.deploy();

    // Wait for deployment to complete
    await dataVault.waitForDeployment();

    // Get the contract address
    const contractAddress = await dataVault.getAddress();

    console.log("✅ DataVault deployed successfully!");
    console.log("📍 Contract Address:", contractAddress);
    console.log("\n🔥 IMPORTANT: Copy this address to your .env files!");
    console.log(`   - frontend/.env -> REACT_APP_CONTRACT_ADDRESS=${contractAddress}`);
    console.log(`   - backend/.env -> CONTRACT_ADDRESS=${contractAddress}`);
}

// Run the deployment
main()
    .then(() => process.exit(0))
    .catch((error) => {
        console.error("❌ Deployment failed:", error);
        process.exit(1);
    });