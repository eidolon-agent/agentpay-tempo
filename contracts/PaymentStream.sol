// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

/**
 * @title PaymentStream
 * @notice MPP (Machine Payments Protocol) streaming payments for AI agents
 * @dev Enables real-time, per-second streaming payments with atomic settlement
 */
contract PaymentStream {
    error InsufficientFunds();
    error StreamNotFound(uint256 streamId);
    error StreamNotActive(uint256 streamId);
    error StreamAlreadyActive(uint256 streamId);
    error InvalidAmount();
    error Unauthorized();

    struct Stream {
        uint256 id;
        address sender;
        address recipient;
        uint256 amountPerSecond; // wei per second
        uint256 startTime;
        uint256 totalAllocated;
        uint256 totalStreamed;
        uint256 totalClaimed;
        bool isActive;
    }

    mapping(uint256 => Stream) public streams;
    mapping(address => uint256[]) public senderStreams;
    mapping(address => uint256[]) public recipientStreams;
    uint256 public nextStreamId;

    event StreamCreated(
        uint256 indexed streamId,
        address indexed sender,
        address indexed recipient,
        uint256 amountPerSecond,
        uint256 totalAllocated,
        uint256 startTime
    );

    event StreamStarted(uint256 indexed streamId);
    event StreamStopped(uint256 indexed streamId);
    event TokensClaimed(
        uint256 indexed streamId,
        address indexed recipient,
        uint256 amount
    );
    event TokensRefunded(
        uint256 indexed streamId,
        address indexed sender,
        uint256 amount
    );

    constructor() {
        nextStreamId = 1;
    }

    receive() external payable {}

    /**
     * @notice Create a new streaming payment
     * @param recipient Address to receive payments
     * @param amountPerSecond Wei per second to stream
     * @param totalAmount Total amount to allocate
     * @return streamId The created stream ID
     */
    function createStream(
        address recipient,
        uint256 amountPerSecond,
        uint256 totalAmount
    ) external payable returns (uint256 streamId) {
        if (recipient == address(0) || amountPerSecond == 0 || totalAmount == 0) {
            revert InvalidAmount();
        }

        if (msg.value != totalAmount) {
            revert InsufficientFunds();
        }

        streamId = nextStreamId++;
        
        Stream storage stream = streams[streamId];
        stream.id = streamId;
        stream.sender = msg.sender;
        stream.recipient = recipient;
        stream.amountPerSecond = amountPerSecond;
        stream.startTime = block.timestamp;
        stream.totalAllocated = totalAmount;
        stream.totalStreamed = 0;
        stream.totalClaimed = 0;
        stream.isActive = false;

        senderStreams[msg.sender].push(streamId);
        recipientStreams[recipient].push(streamId);

        emit StreamCreated(
            streamId,
            msg.sender,
            recipient,
            amountPerSecond,
            totalAmount,
            block.timestamp
        );
    }

    /**
     * @notice Start a streaming payment
     * @param streamId ID of the stream to start
     */
    function startStream(uint256 streamId) external {
        Stream storage stream = streams[streamId];
        
        if (stream.id == 0) revert StreamNotFound(streamId);
        if (stream.sender != msg.sender) revert Unauthorized();
        if (stream.isActive) revert StreamAlreadyActive(streamId);

        stream.isActive = true;
        emit StreamStarted(streamId);
    }

    /**
     * @notice Stop a streaming payment
     * @param streamId ID of the stream to stop
     */
    function stopStream(uint256 streamId) external {
        Stream storage stream = streams[streamId];
        
        if (stream.id == 0) revert StreamNotFound(streamId);
        if (stream.isActive != (stream.sender == msg.sender || stream.recipient == msg.sender)) {
            revert Unauthorized();
        }
        if (!stream.isActive) revert StreamNotActive(streamId);

        stream.isActive = false;
        emit StreamStopped(streamId);
    }

    /**
     * @notice Calculate how much has been streamed so far
     * @param streamId ID of the stream
     * @return Amount streamed in wei
     */
    function getStreamedAmount(uint256 streamId) public view returns (uint256) {
        Stream storage stream = streams[streamId];
        if (!stream.isActive) {
            return stream.totalStreamed;
        }

        uint256 timeElapsed = block.timestamp - stream.startTime;
        uint256 theoreticalStreamed = timeElapsed * stream.amountPerSecond;
        
        return theoreticalStreamed > (stream.totalAllocated - stream.totalClaimed) 
            ? (stream.totalAllocated - stream.totalClaimed) 
            : theoreticalStreamed;
    }

    /**
     * @notice Get available balance for recipient to claim
     * @param streamId ID of the stream
     * @return Claimable amount in wei
     */
    function getClaimableAmount(uint256 streamId) public view returns (uint256) {
        Stream storage stream = streams[streamId];
        uint256 currentStreamed = getStreamedAmount(streamId);
        return currentStreamed - stream.totalClaimed;
    }

    /**
     * @notice Claim streamed tokens
     * @param streamId ID of the stream
     */
    function claim(uint256 streamId) external {
        Stream storage stream = streams[streamId];
        
        if (stream.id == 0) revert StreamNotFound(streamId);
        if (stream.recipient != msg.sender) revert Unauthorized();

        uint256 claimable = getClaimableAmount(streamId);
        if (claimable == 0) return;

        stream.totalClaimed += claimable;
        stream.totalStreamed = getStreamedAmount(streamId);

        if (address(this).balance < claimable) {
            revert InsufficientFunds();
        }

        (bool success, ) = payable(msg.sender).call{value: claimable}("");
        if (!success) revert InsufficientFunds();

        emit TokensClaimed(streamId, msg.sender, claimable);
    }

    /**
     * @notice Get remaining balance that can be refunded to sender
     * @param streamId ID of the stream
     * @return Refundable amount in wei
     */
    function getRefundableAmount(uint256 streamId) public view returns (uint256) {
        Stream storage stream = streams[streamId];
        uint256 totalClaimed = stream.totalClaimed;
        uint256 streamed = getStreamedAmount(streamId);
        
        if (stream.totalAllocated >= totalClaimed + streamed) {
            return stream.totalAllocated - totalClaimed - streamed;
        }
        return 0;
    }

    /**
     * @notice Refund remaining balance to sender
     * @param streamId ID of the stream
     */
    function refund(uint256 streamId) external {
        Stream storage stream = streams[streamId];
        
        if (stream.id == 0) revert StreamNotFound(streamId);
        if (stream.sender != msg.sender) revert Unauthorized();
        if (stream.isActive) revert StreamNotActive(streamId);

        uint256 refundable = getRefundableAmount(streamId);
        if (refundable == 0) return;

        stream.totalClaimed += refundable; // Mark as claimed to prevent double-dipping

        (bool success, ) = payable(msg.sender).call{value: refundable}("");
        if (!success) revert InsufficientFunds();

        emit TokensRefunded(streamId, msg.sender, refundable);
    }

    /**
     * @notice Get stream details
     * @param streamId ID of the stream
     * @return Stream struct
     */
    function getStream(uint256 streamId) external view returns (Stream memory) {
        return streams[streamId];
    }

    /**
     * @notice Get all stream IDs for a sender
     * @param sender Address of sender
     * @return Array of stream IDs
     */
    function getSenderStreams(address sender) external view returns (uint256[] memory) {
        return senderStreams[sender];
    }

    /**
     * @notice Get all stream IDs for a recipient
     * @param recipient Address of recipient
     * @return Array of stream IDs
     */
    function getRecipientStreams(address recipient) external view returns (uint256[] memory) {
        return recipientStreams[recipient];
    }
}
