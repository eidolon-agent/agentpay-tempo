// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

/**
 * @title AgentRegistry
 * @notice Marketplace for AI agents with reputation & streaming payments
 * @dev Integrates with PaymentStream for real-time agent compensation
 */
contract AgentRegistry {
    error AgentExists(bytes32 agentId);
    error AgentNotFound(bytes32 agentId);
    error Unauthorized();
    error InvalidURI();
    error ReputationTooLow();

    struct Agent {
        bytes32 id;
        string name;
        string uri; // IPFS/URL for agent metadata
        address owner;
        address paymentChannel; // PaymentStream contract
        uint256 reputation; // 0-10000
        uint256 totalEarnings;
        uint256 completedJobs;
        uint256 createdAt;
        bool isActive;
    }

    mapping(bytes32 => Agent) public agents;
    mapping(address => bytes32[]) public ownerAgents;
    mapping(bytes32 => bool) public activeAgents;
    
    uint256 public agentCount;
    
    event AgentRegistered(
        bytes32 indexed agentId,
        address indexed owner,
        string name,
        uint256 reputation
    );
    
    event AgentStatusUpdated(bytes32 indexed agentId, bool isActive);
    event JobCompleted(
        bytes32 indexed agentId,
        address indexed client,
        uint256 payment,
        uint256 reputationBoost
    );
    event PaymentChannelSet(bytes32 indexed agentId, address channel);

    constructor() {
        agentCount = 0;
    }

    /**
     * @notice Register a new AI agent
     * @param name Agent display name
     * @param uri Metadata URI (IPFS or web)
     * @return agentId The created agent ID
     */
    function registerAgent(
        string memory name,
        string memory uri
    ) external returns (bytes32 agentId) {
        if (bytes(name).length == 0 || bytes(uri).length == 0) {
            revert InvalidURI();
        }

        agentId = keccak256(abi.encodePacked(name, msg.sender, block.timestamp));
        
        if (agents[agentId].id != bytes32(0)) {
            revert AgentExists(agentId);
        }

        Agent storage agent = agents[agentId];
        agent.id = agentId;
        agent.name = name;
        agent.uri = uri;
        agent.owner = msg.sender;
        agent.paymentChannel = address(0);
        agent.reputation = 100; // Starting reputation
        agent.totalEarnings = 0;
        agent.completedJobs = 0;
        agent.createdAt = block.timestamp;
        agent.isActive = false;

        ownerAgents[msg.sender].push(agentId);
        agentCount++;

        emit AgentRegistered(agentId, msg.sender, name, agent.reputation);
    }

    /**
     * @notice Set payment channel for agent
     * @param agentId Agent ID
     * @param channel Address of PaymentStream contract
     */
    function setPaymentChannel(bytes32 agentId, address channel) external {
        Agent storage agent = agents[agentId];
        if (agent.id == bytes32(0)) revert AgentNotFound(agentId);
        if (agent.owner != msg.sender) revert Unauthorized();

        agent.paymentChannel = channel;
        emit PaymentChannelSet(agentId, channel);
    }

    /**
     * @notice Activate an agent
     * @param agentId Agent ID
     */
    function activateAgent(bytes32 agentId) external {
        Agent storage agent = agents[agentId];
        if (agent.id == bytes32(0)) revert AgentNotFound(agentId);
        if (agent.owner != msg.sender) revert Unauthorized();
        if (agent.paymentChannel == address(0)) {
            revert("Payment channel required");
        }

        agent.isActive = true;
        activeAgents[agentId] = true;
        emit AgentStatusUpdated(agentId, true);
    }

    /**
     * @notice Deactivate an agent
     * @param agentId Agent ID
     */
    function deactivateAgent(bytes32 agentId) external {
        Agent storage agent = agents[agentId];
        if (agent.id == bytes32(0)) revert AgentNotFound(agentId);
        if (agent.owner != msg.sender) revert Unauthorized();

        agent.isActive = false;
        activeAgents[agentId] = false;
        emit AgentStatusUpdated(agentId, false);
    }

    /**
     * @notice Record job completion and update reputation
     * @param agentId Agent ID
     * @param client Client address
     * @param payment Amount paid
     * @param qualityScore Job quality (1-10)
     */
    function completeJob(
        bytes32 agentId,
        address client,
        uint256 payment,
        uint256 qualityScore
    ) external {
        Agent storage agent = agents[agentId];
        if (agent.id == bytes32(0)) revert AgentNotFound(agentId);
        if (!agent.isActive) revert("Agent not active");
        if (qualityScore == 0 || qualityScore > 10) {
            revert InvalidURI();
        }

        agent.totalEarnings += payment;
        agent.completedJobs++;
        
        // Reputation update based on quality
        uint256 reputationBoost = (qualityScore * 10);
        agent.reputation = min(agent.reputation + reputationBoost, 10000);

        emit JobCompleted(agentId, client, payment, reputationBoost);
    }

    /**
     * @notice Get agent details
     * @param agentId Agent ID
     * @return Agent struct
     */
    function getAgent(bytes32 agentId) external view returns (Agent memory) {
        if (agents[agentId].id == bytes32(0)) revert AgentNotFound(agentId);
        return agents[agentId];
    }

    /**
     * @notice Get all agents owned by an address
     * @param owner Address
     * @return Array of agent IDs
     */
    function getOwnerAgents(address owner) external view returns (bytes32[] memory) {
        return ownerAgents[owner];
    }

    /**
     * @notice Get total active agents
     * @return Count of active agents
     */
    function getTotalActiveAgents() external view returns (uint256) {
        return agentCount;
    }

    /**
     * @notice Update agent metadata
     * @param agentId Agent ID
     * @param newName Updated name
     * @param newUri Updated URI
     */
    function updateAgent(
        bytes32 agentId,
        string memory newName,
        string memory newUri
    ) external {
        Agent storage agent = agents[agentId];
        if (agent.id == bytes32(0)) revert AgentNotFound(agentId);
        if (agent.owner != msg.sender) revert Unauthorized();
        if (bytes(newName).length == 0 || bytes(newUri).length == 0) {
            revert InvalidURI();
        }

        agent.name = newName;
        agent.uri = newUri;
    }

    /**
     * @notice Calculate reputation score (0-100)
     * @param agentId Agent ID
     * @return Reputation score
     */
    function calculateReputation(bytes32 agentId) external view returns (uint256) {
        Agent storage agent = agents[agentId];
        if (agent.id == bytes32(0)) return 0;
        
        uint256 baseReputation = agent.reputation;
        uint256 jobBonus = (agent.completedJobs * 5);
        uint256 earningsBonus = (agent.totalEarnings / 1 ether) * 2;
        
        return min(baseReputation + jobBonus + earningsBonus, 10000) / 100;
    }

    /**
     * @notice Get agent by index for owner
     * @param owner Address
     * @param index Index in array
     * @return Agent ID
     */
    function getAgentByIndex(address owner, uint256 index) external view returns (bytes32) {
        return ownerAgents[owner][index];
    }

    /**
     * @dev Helper function to get minimum of two numbers
     */
    function min(uint256 a, uint256 b) internal pure returns (uint256) {
        return a < b ? a : b;
    }
}
